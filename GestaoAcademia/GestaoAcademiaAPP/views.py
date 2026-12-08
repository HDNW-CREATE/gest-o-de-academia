from datetime import date
from decimal import Decimal

from django import forms
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q, Sum
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .acesso import staff_required
from .models import (Aluno, Aula, Equipamento, Horario, Instrutor,
                     Matricula, Pagamento, Plano, Presenca, Turma)
from .registry import ENTIDADES


def _config(slug):
    if slug not in ENTIDADES:
        raise Http404("Entidade não encontrada")
    return ENTIDADES[slug]


def _form_class(model):
    """Cria um formulário automático para o model, com widgets de data/hora."""
    # "imc" é calculado sozinho e "usuario" (conta do aluno) é criado pelo próprio aluno em /cadastro/
    campos = [f.name for f in model._meta.fields if not f.primary_key and f.name not in ("imc", "usuario")]
    campos += [f.name for f in model._meta.many_to_many]

    def widget(field, **kwargs):
        tipo = field.get_internal_type()
        if tipo == "DateField":
            return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
        if tipo == "TimeField":
            return forms.TimeInput(attrs={"type": "time"}, format="%H:%M")
        if tipo == "TextField":
            return forms.Textarea(attrs={"rows": 3})
        return None

    widgets = {}
    for f in model._meta.fields:
        w = widget(f)
        if w is not None:
            widgets[f.name] = w
    for f in model._meta.many_to_many:
        widgets[f.name] = forms.CheckboxSelectMultiple
    Base = modelform_factory(model, fields=campos, widgets=widgets)

    class Form(Base):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for campo in self.fields.values():
                if hasattr(campo, "empty_label") and campo.empty_label is not None:
                    campo.empty_label = "Selecione..."
                elif isinstance(campo, forms.TypedChoiceField) and campo.choices and campo.choices[0][0] == "":
                    campo.choices = [("", "Selecione...")] + list(campo.choices)[1:]

    return Form


def model_field_is_m2m(obj, campo):
    return any(f.name == campo for f in obj._meta.many_to_many)


# Cor do "selo" de cada status (verde = ok, amarelo = atenção, vermelho = problema)
COR_STATUS = {
    "ATIVA": "ok", "PAGO": "ok", "OK": "ok", "REALIZADA": "ok",
    "PENDENTE": "aviso", "AGENDADA": "info", "TRANCADA": "aviso", "MANUTENCAO": "aviso",
    "ATRASADO": "perigo", "CANCELADA": "perigo", "QUEBRADO": "perigo", "ENCERRADA": "neutro",
}


def moeda(valor):
    """Formata 1234.5 como 'R$ 1.234,50'."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def _valor(obj, campo):
    """Pega o valor de um campo já formatado para exibir na tabela."""
    if hasattr(obj, f"get_{campo}_display"):
        return getattr(obj, f"get_{campo}_display")()
    if model_field_is_m2m(obj, campo):
        nomes = [str(x) for x in getattr(obj, campo).all()]
        return ", ".join(nomes) if nomes else "—"
    valor = getattr(obj, campo)
    if isinstance(valor, bool):
        return "Sim" if valor else "Não"
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if hasattr(valor, "strftime"):
        return valor.strftime("%H:%M")
    if valor in (None, ""):
        return "—"
    if isinstance(valor, Decimal) and "valor" in campo:
        return moeda(valor)
    return valor


def _celula(obj, campo):
    """Valor da célula + estilo (selo colorido para status e Sim/Não)."""
    texto = _valor(obj, campo)
    selo = None
    bruto = getattr(obj, campo, None)
    if hasattr(obj, f"get_{campo}_display") and campo != "dia_semana":
        selo = COR_STATUS.get(bruto, "neutro")
    elif isinstance(bruto, bool):
        selo = "ok" if bruto else "perigo"
    numero = isinstance(bruto, (int, Decimal)) and not isinstance(bruto, bool)
    return {"texto": texto, "selo": selo, "numero": numero}


# ---------------- Painel inicial ----------------

def _meses_anteriores(hoje, quantidade):
    """Lista (ano, mês) dos últimos meses, do mais antigo para o atual."""
    meses = []
    ano, mes = hoje.year, hoje.month
    for _ in range(quantidade):
        meses.append((ano, mes))
        mes -= 1
        if mes == 0:
            ano, mes = ano - 1, 12
    return list(reversed(meses))


NOMES_MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


@staff_required
def painel(request):
    hoje = date.today()
    pagos = Pagamento.objects.filter(status="PAGO")

    # Receita dos últimos 6 meses (gráfico de barras)
    receita = []
    for ano, mes in _meses_anteriores(hoje, 6):
        total = pagos.filter(data_pagamento__year=ano, data_pagamento__month=mes)                      .aggregate(t=Sum("valor"))["t"] or 0
        receita.append({"rotulo": NOMES_MES[mes - 1], "valor": total, "texto": moeda(total)})
    maior = max((r["valor"] for r in receita), default=0) or 1
    for r in receita:
        r["altura"] = round(r["valor"] / maior * 100) if r["valor"] else 0

    # Matrículas ativas por plano
    planos = list(Plano.objects.annotate(
        ativos=Count("matriculas", filter=Q(matriculas__status="ATIVA"))
    ).order_by("-ativos"))
    maior_plano = max((p.ativos for p in planos), default=0) or 1
    for p in planos:
        p.largura = round(p.ativos / maior_plano * 100)

    receita_mes = receita[-1]["valor"]
    contexto = {
        "hoje": hoje,
        "total_alunos": Aluno.objects.count(),
        "matriculas_ativas": Matricula.objects.filter(status="ATIVA").count(),
        "total_instrutores": Instrutor.objects.count(),
        "total_turmas": Turma.objects.count(),
        "receita_mes": moeda(receita_mes),
        "receita": receita,
        "planos": planos,
        "pagamentos_pendentes": Pagamento.objects.exclude(status="PAGO").count(),
        "lista_pendentes": Pagamento.objects.exclude(status="PAGO")
                               .select_related("matricula__aluno").order_by("data_pagamento")[:5],
        "equip_manutencao": Equipamento.objects.exclude(status_manutencao="OK").count(),
        "presencas_hoje": Presenca.objects.filter(aula__data=hoje, presente=True).count(),
        "proximas_aulas": Aula.objects.filter(data__gte=hoje, status="AGENDADA")
                              .select_related("turma", "horario").order_by("data")[:5],
        "horarios": Horario.objects.select_related("turma__instrutor__funcionario")[:6],
    }
    return render(request, "academia/painel.html", contexto)


# ---------------- CRUD genérico ----------------

@staff_required
def listar(request, slug):
    cfg = _config(slug)
    model = cfg["model"]
    qs = model.objects.all()

    busca = request.GET.get("q", "").strip()
    if busca:
        filtro = Q()
        for campo in cfg["busca"]:
            filtro |= Q(**{f"{campo}__icontains": busca})
        qs = qs.filter(filtro).distinct()

    colunas = cfg["colunas"]
    m2m = {f.name for f in model._meta.many_to_many}

    # Ordenação clicando no cabeçalho (?ordem=nome ou ?ordem=-nome)
    ordem = request.GET.get("ordem", "")
    if ordem.lstrip("-") in colunas and ordem.lstrip("-") not in m2m:
        qs = qs.order_by(ordem, "pk")

    cabecalhos = []
    for c in colunas:
        ordenavel = c not in m2m
        ativo = ordem.lstrip("-") == c
        cabecalhos.append({
            "nome": model._meta.get_field(c).verbose_name.capitalize(),
            "ordenavel": ordenavel,
            "ativo": ativo,
            "desc": ativo and ordem.startswith("-"),
            "link": ("-" + c) if ordem == c else c,
        })

    pagina = Paginator(qs, 15).get_page(request.GET.get("pagina"))
    linhas = [{"pk": obj.pk, "celulas": [_celula(obj, c) for c in colunas]} for obj in pagina]

    return render(request, "academia/lista.html", {
        "slug": slug, "cfg": cfg, "titulo": model._meta.verbose_name_plural.capitalize(),
        "singular": model._meta.verbose_name, "cabecalhos": cabecalhos,
        "linhas": linhas, "busca": busca, "ordem": ordem,
        "pagina": pagina, "total": pagina.paginator.count,
    })


@staff_required
def formulario(request, slug, pk=None):
    cfg = _config(slug)
    model = cfg["model"]
    obj = get_object_or_404(model, pk=pk) if pk else None
    Form = _form_class(model)

    if request.method == "POST":
        form = Form(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f"{model._meta.verbose_name.capitalize()} salvo(a) com sucesso!")
            return redirect("listar", slug=slug)
    else:
        form = Form(instance=obj)

    return render(request, "academia/form.html", {
        "slug": slug, "cfg": cfg, "form": form, "obj": obj,
        "titulo": ("Editar " if obj else "Cadastrar ") + model._meta.verbose_name,
        "voltar": model._meta.verbose_name_plural.capitalize(),
    })


@staff_required
def excluir(request, slug, pk):
    cfg = _config(slug)
    model = cfg["model"]
    obj = get_object_or_404(model, pk=pk)

    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Registro excluído.")
        except ProtectedError:
            messages.error(request, "Não dá para excluir: existem outros registros ligados a este.")
        return redirect("listar", slug=slug)

    return render(request, "academia/excluir.html", {
        "slug": slug, "cfg": cfg, "obj": obj,
        "singular": model._meta.verbose_name,
    })
