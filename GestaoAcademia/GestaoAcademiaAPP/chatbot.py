"""
Iron, o mascote-assistente da IronFit.

Monta a configuração do chatbot (o que ele oferece e para onde cada opção leva).
Funciona no site (/...) e no ADM (/admin/...): os links mudam conforme o lugar.
"""
from django.urls import NoReverseMatch, reverse

# (id, slug no site, model no ADM, texto do botão, ícone, aparece como atalho?)
ACOES = [
    ("aluno",       "alunos",       "aluno",           "Adicionar aluno",        "🧍", True),
    ("equipamento", "equipamentos", "equipamento",     "Adicionar máquina",      "⚙️", True),
    ("matricula",   "matriculas",   "matricula",       "Nova matrícula",         "📝", True),
    ("pagamento",   "pagamentos",   "pagamento",       "Registrar pagamento",    "💰", True),
    ("aula",        "aulas",        "aula",            "Agendar aula",           "🤸", True),
    ("presenca",    "presencas",    "presenca",        "Lançar presença",        "✅", True),
    ("avaliacao",   "avaliacoes",   "avaliacaofisica", "Nova avaliação física",  "📏", True),
    ("turma",       "turmas",       "turma",           "Nova turma",             "👥", False),
    ("instrutor",   "instrutores",  "instrutor",       "Novo instrutor",         "🏋️", False),
    ("funcionario", "funcionarios", "funcionario",     "Novo funcionário",       "💼", False),
    ("plano",       "planos",       "plano",           "Novo plano",             "📋", False),
    ("modalidade",  "modalidades",  "modalidade",      "Nova modalidade",        "🏷️", False),
    ("horario",     "horarios",     "horario",         "Novo horário",           "🕒", False),
    ("endereco",    "enderecos",    "endereco",        "Novo endereço",          "🏠", False),
    ("cargo",       "cargos",       "cargo",           "Novo cargo",             "🎖️", False),
]


def _rev(nome, *args):
    try:
        return reverse(nome, args=args)
    except NoReverseMatch:
        return None


# Área do Aluno: o Iron leva para as páginas do aluno (só consulta, nada de cadastro).
# (id usado nas palavras-chave do chatbot.js, rota, texto, ícone, atalho?)
ACOES_ALUNO = [
    ("pagamento", "aluno_pagamentos", "Ver meus pagamentos",  "💰", True),
    ("aula",      "aluno_aulas",      "Ver aulas e horários", "🤸", True),
    ("presenca",  "aluno_presencas",  "Ver minhas presenças", "✅", True),
    ("avaliacao", "aluno_avaliacoes", "Ver minhas avaliações", "📏", True),
    ("matricula", "aluno_matricula",  "Ver minha matrícula",  "📝", False),
    ("plano",     "aluno_matricula",  "Ver meu plano",        "📋", False),
    ("horario",   "aluno_aulas",      "Ver grade de horários", "🕒", False),
    ("turma",     "aluno_aulas",      "Ver turmas",           "👥", False),
    ("aluno",     "aluno_dados",      "Ver meus dados",       "🧍", False),
    ("endereco",  "aluno_dados",      "Ver meu endereço",     "🏠", False),
]


def config_aluno():
    acoes = []
    for id_, rota, rotulo, icone, atalho in ACOES_ALUNO:
        url = _rev(rota)
        acoes.append({"id": id_, "rotulo": rotulo, "icone": icone, "atalho": atalho, "add": url, "lista": url})
    return {
        "modo": "aluno",
        "acoes": acoes,
        "pendentes": _rev("aluno_pagamentos"),
        "inicio": _rev("aluno_inicio"),
        "outro": _rev("aluno_senha"),
        "outroRotulo": "Trocar minha senha",
        "boasVindas": "Quer ver seus <b>pagamentos</b>, a <b>grade de aulas</b> ou suas <b>avaliações</b>?",
        "naoEntendi": "Hmm, não entendi 🤔. Tenta algo como <i>“meus pagamentos”</i>, "
                      "<i>“horário das aulas”</i> ou <i>“meu IMC”</i>. Ou escolhe aqui:",
    }


def config(request):
    if request.path.startswith("/aluno/"):
        return config_aluno()
    no_adm = request.path.startswith("/admin/")
    acoes = []
    for id_, slug, model, rotulo, icone, atalho in ACOES:
        if no_adm:
            add = _rev(f"admin:academia_{model}_add")
            lista = _rev(f"admin:academia_{model}_changelist")
        else:
            add = _rev("novo", slug)
            lista = _rev("listar", slug)
        if add or lista:
            acoes.append({"id": id_, "rotulo": rotulo, "icone": icone, "atalho": atalho,
                          "add": add, "lista": lista})

    if no_adm:
        pendentes = (_rev("admin:academia_pagamento_changelist") or "") + "?status__in=PENDENTE,ATRASADO"
        inicio, outro, outro_rotulo = _rev("admin:index"), _rev("painel"), "Ir para o sistema"
    else:
        pendentes = (_rev("listar", "pagamentos") or "") + "?q=PENDENTE"
        inicio, outro, outro_rotulo = _rev("painel"), _rev("admin:index"), "Ir para o ADM"

    return {
        "modo": "adm" if no_adm else "site",
        "acoes": acoes,
        "pendentes": pendentes,
        "inicio": inicio,
        "outro": outro,
        "outroRotulo": outro_rotulo,
    }
