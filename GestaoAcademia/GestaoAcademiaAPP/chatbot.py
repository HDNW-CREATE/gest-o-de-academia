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


def config(request):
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
