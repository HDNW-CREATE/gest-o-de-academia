"""
Telas de entrada/cadastro e a Área do Aluno (/aluno/).

O aluno só vê os próprios dados, sempre somente leitura (a única coisa que ele
altera é a própria senha).
"""
import calendar
from urllib.parse import urlencode
from datetime import date

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
import logging

from django.db import transaction
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.utils.dateformat import format as formatar_data
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache

from .acesso import aluno_required, destino_do_usuario
from .forms import CadastroForm, EntrarForm, TrocarSenhaForm
from .models import DIAS_SEMANA, Aula, Horario, Pagamento, Presenca
from .views import COR_STATUS, moeda

BACKEND = "GestaoAcademiaAPP.backends.EmailBackend"
logger = logging.getLogger(__name__)


# =====================================================================
# Entrar, cadastrar e sair
# =====================================================================

def _proximo_seguro(request):
    proximo = request.POST.get("next") or request.GET.get("next") or ""
    if proximo and url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()},
                                                   require_https=request.is_secure()):
        return proximo
    return ""


@never_cache  # o navegador não guarda a tela: o código CSRF do formulário está sempre atualizado
def entrar(request):
    """Tela de entrada (também é a página inicial "/")."""
    if request.user.is_authenticated:
        return redirect(destino_do_usuario(request.user))

    form = EntrarForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.user, backend=BACKEND)
        return redirect(_proximo_seguro(request) or destino_do_usuario(form.user))

    return render(request, "academia/auth/entrar.html", {"form": form, "next": _proximo_seguro(request)})


@never_cache
def cadastro(request):
    """O aluno cria a conta com e-mail e senha e já entra logado (sem confirmação)."""
    if request.user.is_authenticated:
        return redirect(destino_do_usuario(request.user))

    form = CadastroForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            aluno, email = form.aluno, form.cleaned_data["email"]
            partes = aluno.nome.split(" ", 1)
            with transaction.atomic():
                user = get_user_model().objects.create_user(
                    username=email, email=email, password=form.cleaned_data["senha1"],
                    first_name=partes[0][:150], last_name=(partes[1] if len(partes) > 1 else "")[:150],
                )
                aluno.usuario = user
                aluno.save(update_fields=["usuario"])
            login(request, user, backend=BACKEND)
            messages.success(request, f"Conta criada! Bem-vindo(a) à IronFit, {partes[0]}! 💪")
            return redirect("aluno_inicio")
        if form.ja_tem_conta:
            messages.info(request, "Você já tem uma conta. Entre com seu e-mail e senha.")
            return redirect("entrar")

    return render(request, "academia/auth/cadastro.html", {"form": form})


def csrf_falhou(request, reason=""):
    """
    Usada no lugar da página "Proibido (403) Verificação CSRF falhou".

    Isso acontece quando o formulário enviado foi aberto antes de um login/saída
    (o código de segurança muda a cada login) ou ficou guardado pelo navegador.
    Em vez de mostrar o erro, volta para a mesma tela, agora com um código novo.
    """
    logger.warning("CSRF falhou em %s: %s", request.path, reason)
    messages.warning(request, "A página tinha expirado. Por favor, tente de novo.")
    if request.method == "POST" and url_has_allowed_host_and_scheme(
        request.path, allowed_hosts={request.get_host()}
    ):
        destino = request.path
        proximo = _proximo_seguro(request)
        if proximo:
            destino += "?" + urlencode({"next": proximo})
        return redirect(destino)
    return redirect("entrar")


def sair(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "Você saiu da sua conta. Até o próximo treino! 👋")
        return redirect("entrar")
    return redirect("inicio")


# =====================================================================
# Ajudantes
# =====================================================================

def _somar_meses(d, n):
    m = d.month - 1 + n
    ano, mes = d.year + m // 12, m % 12 + 1
    return date(ano, mes, min(d.day, calendar.monthrange(ano, mes)[1]))


def classificar_imc(imc):
    """(texto, cor do selo) para um IMC."""
    if imc is None:
        return "—", "neutro"
    v = float(imc)
    if v < 18.5:
        return "Abaixo do peso", "aviso"
    if v < 25:
        return "Peso normal", "ok"
    if v < 30:
        return "Sobrepeso", "aviso"
    return "Obesidade", "perigo"


def mascarar_cpf(cpf):
    digitos = "".join(c for c in cpf if c.isdigit())
    if len(digitos) != 11:
        return "***"
    return f"***.{digitos[3:6]}.{digitos[6:9]}-**"


def _matricula_atual(aluno):
    mats = aluno.matriculas.select_related("plano").order_by("-data_inicio")
    return mats.filter(status="ATIVA").first() or mats.first()


def _pagamentos(aluno):
    return Pagamento.objects.filter(matricula__aluno=aluno).select_related("matricula__plano")


def _resumo_pagamentos(aluno, matricula):
    """Total em aberto e o próximo pagamento (o mais antigo em aberto ou o próximo previsto)."""
    pagamentos = _pagamentos(aluno)
    abertos = pagamentos.exclude(status="PAGO").order_by("data_pagamento")
    total_aberto = abertos.aggregate(t=Sum("valor"))["t"] or 0

    proximo = None
    primeiro_aberto = abertos.first()
    if primeiro_aberto:
        proximo = {"data": primeiro_aberto.data_pagamento, "valor": moeda(primeiro_aberto.valor),
                   "status": primeiro_aberto.get_status_display(),
                   "selo": COR_STATUS.get(primeiro_aberto.status, "neutro"), "previsto": False}
    elif matricula and matricula.status == "ATIVA":
        ultimo_pago = pagamentos.filter(status="PAGO").order_by("-data_pagamento").first()
        base = ultimo_pago.data_pagamento if ultimo_pago else matricula.data_inicio
        proximo = {"data": _somar_meses(base, 1), "valor": moeda(matricula.plano.valor_mensal),
                   "status": "Previsto", "selo": "info", "previsto": True}
    return {"total_aberto": moeda(total_aberto), "tem_aberto": total_aberto > 0,
            "qtd_aberto": abertos.count(), "proximo": proximo}


def _proximas_aulas(hoje, limite):
    return (Aula.objects.filter(data__gte=hoje, status="AGENDADA")
            .select_related("turma__modalidade", "turma__instrutor__funcionario", "horario")
            .order_by("data", "horario__hora_inicio")[:limite])


def _contexto(request, aba, **extra):
    return {"aluno": request.aluno, "aba": aba, "hoje": date.today(), **extra}


# =====================================================================
# Área do Aluno
# =====================================================================

@aluno_required
def inicio(request):
    aluno, hoje = request.aluno, date.today()
    matricula = _matricula_atual(aluno)
    presencas_mes = Presenca.objects.filter(aluno=aluno, aula__data__year=hoje.year, aula__data__month=hoje.month)
    ultima = aluno.avaliacoes.order_by("-data_avaliacao").first()
    imc_texto, imc_selo = classificar_imc(ultima.imc if ultima else None)

    return render(request, "academia/aluno/inicio.html", _contexto(
        request, "inicio",
        primeiro_nome=aluno.nome.split(" ")[0],
        matricula=matricula,
        matricula_selo=COR_STATUS.get(matricula.status, "neutro") if matricula else "neutro",
        pag=_resumo_pagamentos(aluno, matricula),
        presentes_mes=presencas_mes.filter(presente=True).count(),
        faltas_mes=presencas_mes.filter(presente=False).count(),
        nome_mes=formatar_data(hoje, "F").lower(),
        ultima=ultima, imc_texto=imc_texto, imc_selo=imc_selo,
        proximas_aulas=_proximas_aulas(hoje, 4),
    ))


@aluno_required
def minha_matricula(request):
    aluno, hoje = request.aluno, date.today()
    matricula = _matricula_atual(aluno)
    progresso = dias_restantes = None
    if matricula and matricula.data_fim:
        total = (matricula.data_fim - matricula.data_inicio).days or 1
        passados = (hoje - matricula.data_inicio).days
        progresso = max(0, min(100, round(passados / total * 100)))
        dias_restantes = (matricula.data_fim - hoje).days

    historico = [
        {"obj": m, "selo": COR_STATUS.get(m.status, "neutro"), "valor": moeda(m.plano.valor_mensal)}
        for m in aluno.matriculas.select_related("plano").order_by("-data_inicio")
    ]
    contexto = _contexto(
        request, "matricula",
        matricula=matricula,
        matricula_selo=COR_STATUS.get(matricula.status, "neutro") if matricula else "neutro",
        progresso=progresso, dias_restantes=dias_restantes, historico=historico,
        dias_desde_fim=-dias_restantes if dias_restantes is not None and dias_restantes < 0 else None,
    )
    if matricula:
        plano = matricula.plano
        contexto["valor_mensal"] = moeda(plano.valor_mensal)
        contexto["valor_total"] = moeda(plano.valor_mensal * plano.duracao_meses)
    return render(request, "academia/aluno/matricula.html", contexto)


@aluno_required
def pagamentos(request):
    aluno = request.aluno
    matricula = _matricula_atual(aluno)
    lista = [
        {"obj": p, "valor": moeda(p.valor), "selo": COR_STATUS.get(p.status, "neutro")}
        for p in _pagamentos(aluno).order_by("-data_pagamento")
    ]
    total_pago = _pagamentos(aluno).filter(status="PAGO").aggregate(t=Sum("valor"))["t"] or 0
    return render(request, "academia/aluno/pagamentos.html", _contexto(
        request, "pagamentos", pagamentos=lista, pag=_resumo_pagamentos(aluno, matricula),
        total_pago=moeda(total_pago),
    ))


@aluno_required
def aulas(request):
    hoje = date.today()
    codigo_hoje = DIAS_SEMANA[hoje.weekday()][0]  # weekday(): 0 = segunda
    por_dia = {codigo: [] for codigo, _ in DIAS_SEMANA}
    for h in Horario.objects.select_related("turma__modalidade", "turma__instrutor__funcionario"):
        por_dia[h.dia_semana].append(h)
    grade = [
        {"codigo": codigo, "nome": nome, "hoje": codigo == codigo_hoje,
         "horarios": sorted(por_dia[codigo], key=lambda h: h.hora_inicio)}
        for codigo, nome in DIAS_SEMANA
    ]
    return render(request, "academia/aluno/aulas.html", _contexto(
        request, "aulas", grade=grade, proximas_aulas=_proximas_aulas(hoje, 10),
    ))


@aluno_required
def presencas(request):
    aluno, hoje = request.aluno, date.today()
    todas = Presenca.objects.filter(aluno=aluno).select_related("aula__turma", "aula__horario") \
                            .order_by("-aula__data", "-aula__horario__hora_inicio")
    do_mes = todas.filter(aula__data__year=hoje.year, aula__data__month=hoje.month)
    total = todas.count()
    presentes = todas.filter(presente=True).count()
    return render(request, "academia/aluno/presencas.html", _contexto(
        request, "presencas",
        presencas=todas,
        presentes_mes=do_mes.filter(presente=True).count(),
        faltas_mes=do_mes.filter(presente=False).count(),
        nome_mes=formatar_data(hoje, "F").lower(),
        frequencia=round(presentes / total * 100) if total else None,
    ))


@aluno_required
def avaliacoes(request):
    aluno = request.aluno
    lista = list(aluno.avaliacoes.select_related("instrutor__funcionario").order_by("data_avaliacao"))
    for a in lista:
        a.classe_texto, a.classe_selo = classificar_imc(a.imc)

    # gráfico do peso (até as 8 últimas avaliações)
    grafico = lista[-8:]
    maior = max((float(a.peso) for a in grafico), default=0) or 1
    barras = [{"rotulo": f"{a.data_avaliacao:%d/%m}", "valor": a.peso,
               "altura": round(float(a.peso) / maior * 100)} for a in grafico]

    # IMC em barras horizontais (escala até 40)
    imcs = [{"rotulo": f"{a.data_avaliacao:%d/%m/%Y}", "valor": a.imc, "selo": a.classe_selo,
             "largura": min(100, round(float(a.imc) / 40 * 100)) if a.imc else 0} for a in grafico]

    variacao = None
    if len(lista) >= 2:
        diff = lista[-1].peso - lista[0].peso
        variacao = {"valor": abs(diff), "sinal": "+" if diff > 0 else ("−" if diff < 0 else ""),
                    "desde": lista[0].data_avaliacao}

    return render(request, "academia/aluno/avaliacoes.html", _contexto(
        request, "avaliacoes",
        avaliacoes=list(reversed(lista)), ultima=lista[-1] if lista else None,
        barras=barras, imcs=imcs, variacao=variacao,
    ))


@aluno_required
def meus_dados(request):
    aluno = request.aluno
    hoje = date.today()
    n = aluno.data_nascimento
    idade = hoje.year - n.year - ((hoje.month, hoje.day) < (n.month, n.day))
    return render(request, "academia/aluno/meus_dados.html", _contexto(
        request, "dados", cpf_mascarado=mascarar_cpf(aluno.cpf), idade=idade,
    ))


@aluno_required
def trocar_senha(request):
    form = TrocarSenhaForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)  # continua logado depois de trocar a senha
        messages.success(request, "Senha alterada com sucesso! 🔒")
        return redirect("aluno_dados")
    return render(request, "academia/aluno/senha.html", _contexto(request, "senha", form=form))
