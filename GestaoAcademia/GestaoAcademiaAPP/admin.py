"""
Telas do ADM (/admin/) para as 15 entidades.

Cada cadastro tem: colunas úteis, busca, filtros na lateral, selos coloridos de status,
ações em massa (ex.: "marcar como pago") e, quando faz sentido, os registros relacionados
na mesma tela (ex.: pagamentos dentro da matrícula).
"""
from datetime import date

from django.contrib import admin, messages
from django.db.models import Count, Q
from django.utils.html import format_html

from . import models as m
from .views import COR_STATUS, moeda

CORES = {
    "ok": ("#1f7a3a", "#e3f6e8"),
    "aviso": ("#8a5a00", "#fff1d6"),
    "perigo": ("#b42318", "#fde7e5"),
    "info": ("#1d5fa8", "#e1eefb"),
    "neutro": ("#4b5563", "#eceff3"),
}


def selo(texto, tipo):
    cor, fundo = CORES.get(tipo, CORES["neutro"])
    return format_html(
        '<span class="selo-adm" style="color:{};background:{}">{}</span>', cor, fundo, texto)


def selo_status(obj, campo):
    valor = getattr(obj, campo)
    return selo(getattr(obj, f"get_{campo}_display")(), COR_STATUS.get(valor, "neutro"))


class BaseAdmin(admin.ModelAdmin):
    list_per_page = 25
    empty_value_display = "—"
    save_on_top = True


def acao_mudar_status(campo, valor, rotulo):
    """Cria uma ação em massa que troca o status dos itens selecionados."""
    def acao(modeladmin, request, queryset):
        total = queryset.update(**{campo: valor})
        modeladmin.message_user(request, f"{total} registro(s) atualizado(s): {rotulo}.", messages.SUCCESS)
    acao.short_description = f"Marcar selecionados como: {rotulo}"
    acao.__name__ = f"marcar_{campo}_{valor.lower()}"
    return acao


# =====================================================================
# EQUIPE
# =====================================================================
@admin.register(m.Cargo)
class CargoAdmin(BaseAdmin):
    list_display = ["nome", "qtd_funcionarios"]
    search_fields = ["nome"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_qtd=Count("funcionarios"))

    @admin.display(description="funcionários", ordering="_qtd")
    def qtd_funcionarios(self, obj):
        return obj._qtd


class InstrutorInline(admin.StackedInline):
    model = m.Instrutor
    extra = 0
    max_num = 1
    can_delete = True
    verbose_name = "dados de instrutor (preencha só se for instrutor)"


@admin.register(m.Funcionario)
class FuncionarioAdmin(BaseAdmin):
    list_display = ["nome", "cpf", "cargo", "e_instrutor"]
    list_filter = ["cargo"]
    search_fields = ["nome", "cpf", "cargo__nome"]
    inlines = [InstrutorInline]

    @admin.display(description="instrutor?", boolean=True)
    def e_instrutor(self, obj):
        return hasattr(obj, "instrutor")


@admin.register(m.Instrutor)
class InstrutorAdmin(BaseAdmin):
    list_display = ["funcionario", "especialidade", "registro_profissional", "qtd_turmas"]
    search_fields = ["funcionario__nome", "especialidade", "registro_profissional"]
    autocomplete_fields = ["funcionario"]
    list_select_related = ["funcionario"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_turmas=Count("turmas"))

    @admin.display(description="turmas", ordering="_turmas")
    def qtd_turmas(self, obj):
        return obj._turmas


# =====================================================================
# ESTRUTURA
# =====================================================================
@admin.register(m.Equipamento)
class EquipamentoAdmin(BaseAdmin):
    list_display = ["nome", "tipo", "status"]
    list_filter = ["status_manutencao", "tipo"]
    search_fields = ["nome", "tipo"]
    actions = [
        acao_mudar_status("status_manutencao", "OK", "Funcionando"),
        acao_mudar_status("status_manutencao", "MANUTENCAO", "Em manutenção"),
        acao_mudar_status("status_manutencao", "QUEBRADO", "Quebrado"),
    ]

    @admin.display(description="situação", ordering="status_manutencao")
    def status(self, obj):
        return selo_status(obj, "status_manutencao")


# =====================================================================
# AULAS
# =====================================================================
@admin.register(m.Modalidade)
class ModalidadeAdmin(BaseAdmin):
    list_display = ["nome", "qtd_turmas"]
    search_fields = ["nome"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_turmas=Count("turmas"))

    @admin.display(description="turmas", ordering="_turmas")
    def qtd_turmas(self, obj):
        return obj._turmas


class HorarioInline(admin.TabularInline):
    model = m.Horario
    extra = 1


@admin.register(m.Turma)
class TurmaAdmin(BaseAdmin):
    list_display = ["nome", "modalidade", "instrutor", "capacidade_maxima", "dias"]
    list_filter = ["modalidade", "instrutor"]
    search_fields = ["nome", "modalidade__nome", "instrutor__funcionario__nome"]
    autocomplete_fields = ["instrutor"]
    filter_horizontal = ["equipamentos"]
    inlines = [HorarioInline]
    list_select_related = ["modalidade", "instrutor__funcionario"]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("horarios")

    @admin.display(description="dias / horários")
    def dias(self, obj):
        itens = [f"{h.dia_semana.title()} {h.hora_inicio:%H:%M}" for h in obj.horarios.all()]
        return ", ".join(itens) or "—"


@admin.register(m.Horario)
class HorarioAdmin(BaseAdmin):
    list_display = ["turma", "dia_semana", "hora_inicio", "hora_fim"]
    list_filter = ["dia_semana", "turma"]
    search_fields = ["turma__nome"]
    autocomplete_fields = ["turma"]


class PresencaInline(admin.TabularInline):
    model = m.Presenca
    extra = 3
    autocomplete_fields = ["aluno"]
    verbose_name_plural = "lista de presença"


@admin.register(m.Aula)
class AulaAdmin(BaseAdmin):
    list_display = ["turma", "data", "horario_fmt", "situacao", "presentes"]
    list_filter = ["status", "turma", "data"]
    search_fields = ["turma__nome"]
    date_hierarchy = "data"
    autocomplete_fields = ["turma", "horario"]
    inlines = [PresencaInline]
    list_select_related = ["turma", "horario"]
    actions = [
        acao_mudar_status("status", "REALIZADA", "Realizada"),
        acao_mudar_status("status", "CANCELADA", "Cancelada"),
        acao_mudar_status("status", "AGENDADA", "Agendada"),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _presentes=Count("presencas", filter=Q(presencas__presente=True)))

    @admin.display(description="horário", ordering="horario__hora_inicio")
    def horario_fmt(self, obj):
        return f"{obj.horario.hora_inicio:%H:%M} – {obj.horario.hora_fim:%H:%M}"

    @admin.display(description="status", ordering="status")
    def situacao(self, obj):
        return selo_status(obj, "status")

    @admin.display(description="presentes", ordering="_presentes")
    def presentes(self, obj):
        return obj._presentes


@admin.register(m.Presenca)
class PresencaAdmin(BaseAdmin):
    list_display = ["aluno", "aula", "presente"]
    list_filter = ["presente", "aula__turma", "aula__data"]
    search_fields = ["aluno__nome", "aula__turma__nome"]
    autocomplete_fields = ["aula", "aluno"]
    list_select_related = ["aluno", "aula__turma"]
    actions = ["marcar_presente", "marcar_falta"]

    @admin.action(description="Marcar selecionados como: Presente")
    def marcar_presente(self, request, queryset):
        self.message_user(request, f"{queryset.update(presente=True)} presença(s) marcada(s).", messages.SUCCESS)

    @admin.action(description="Marcar selecionados como: Falta")
    def marcar_falta(self, request, queryset):
        self.message_user(request, f"{queryset.update(presente=False)} falta(s) marcada(s).", messages.SUCCESS)


# =====================================================================
# ALUNOS
# =====================================================================
@admin.register(m.Endereco)
class EnderecoAdmin(BaseAdmin):
    list_display = ["logradouro", "bairro", "cidade", "estado", "aluno"]
    list_filter = ["cidade", "estado"]
    search_fields = ["logradouro", "bairro", "cidade"]


class MatriculaInline(admin.TabularInline):
    model = m.Matricula
    extra = 0
    show_change_link = True
    fields = ["plano", "data_inicio", "data_fim", "status"]


class AvaliacaoInline(admin.TabularInline):
    model = m.AvaliacaoFisica
    extra = 0
    show_change_link = True
    fields = ["data_avaliacao", "instrutor", "peso", "altura", "imc"]
    readonly_fields = ["imc"]
    autocomplete_fields = ["instrutor"]


@admin.register(m.Aluno)
class AlunoAdmin(BaseAdmin):
    list_display = ["nome", "cpf", "email", "idade", "situacao"]
    search_fields = ["nome", "cpf", "email"]
    list_filter = ["matriculas__status", "matriculas__plano"]
    autocomplete_fields = ["endereco"]
    inlines = [MatriculaInline, AvaliacaoInline]
    fieldsets = [
        ("Dados pessoais", {"fields": ["nome", ("cpf", "data_nascimento"), "email"]}),
        ("Endereço", {"fields": ["endereco"],
                      "description": "Escolha um endereço já cadastrado ou clique no ＋ para cadastrar um novo."}),
        ("Área do Aluno", {"fields": ["usuario"],
                           "description": "A conta é criada pelo próprio aluno em /cadastro/, com o e-mail acima."}),
    ]
    readonly_fields = ["usuario"]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("matriculas")

    @admin.display(description="idade", ordering="-data_nascimento")
    def idade(self, obj):
        hoje = date.today()
        n = obj.data_nascimento
        return hoje.year - n.year - ((hoje.month, hoje.day) < (n.month, n.day))

    @admin.display(description="matrícula")
    def situacao(self, obj):
        mats = list(obj.matriculas.all())
        if any(x.status == "ATIVA" for x in mats):
            return selo("Ativa", "ok")
        if not mats:
            return selo("Sem matrícula", "neutro")
        ultima = max(mats, key=lambda x: x.data_inicio)
        return selo_status(ultima, "status")


@admin.register(m.AvaliacaoFisica)
class AvaliacaoFisicaAdmin(BaseAdmin):
    list_display = ["aluno", "data_avaliacao", "instrutor", "peso", "altura", "imc", "classificacao"]
    list_filter = ["instrutor", "data_avaliacao"]
    search_fields = ["aluno__nome", "instrutor__funcionario__nome"]
    date_hierarchy = "data_avaliacao"
    autocomplete_fields = ["aluno", "instrutor"]
    readonly_fields = ["imc"]
    list_select_related = ["aluno", "instrutor__funcionario"]
    fields = ["aluno", "instrutor", "data_avaliacao", ("peso", "altura"), "imc"]

    @admin.display(description="classificação (IMC)")
    def classificacao(self, obj):
        if obj.imc is None:
            return "—"
        imc = float(obj.imc)
        if imc < 18.5:
            return selo("Abaixo do peso", "aviso")
        if imc < 25:
            return selo("Normal", "ok")
        if imc < 30:
            return selo("Sobrepeso", "aviso")
        return selo("Obesidade", "perigo")


# =====================================================================
# FINANCEIRO
# =====================================================================
@admin.register(m.Plano)
class PlanoAdmin(BaseAdmin):
    list_display = ["nome", "valor", "duracao_meses", "ativos"]
    search_fields = ["nome"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _ativos=Count("matriculas", filter=Q(matriculas__status="ATIVA")))

    @admin.display(description="valor mensal", ordering="valor_mensal")
    def valor(self, obj):
        return moeda(obj.valor_mensal)

    @admin.display(description="matrículas ativas", ordering="_ativos")
    def ativos(self, obj):
        return obj._ativos


class PagamentoInline(admin.TabularInline):
    model = m.Pagamento
    extra = 0
    fields = ["data_pagamento", "valor", "status"]


@admin.register(m.Matricula)
class MatriculaAdmin(BaseAdmin):
    list_display = ["id_matricula", "aluno", "plano", "data_inicio", "data_fim", "situacao"]
    list_display_links = ["id_matricula", "aluno"]
    list_filter = ["status", "plano", "data_inicio"]
    search_fields = ["aluno__nome", "aluno__cpf", "plano__nome"]
    date_hierarchy = "data_inicio"
    autocomplete_fields = ["aluno"]
    inlines = [PagamentoInline]
    list_select_related = ["aluno", "plano"]
    actions = [
        acao_mudar_status("status", "ATIVA", "Ativa"),
        acao_mudar_status("status", "TRANCADA", "Trancada"),
        acao_mudar_status("status", "CANCELADA", "Cancelada"),
        acao_mudar_status("status", "ENCERRADA", "Encerrada"),
    ]

    @admin.display(description="status", ordering="status")
    def situacao(self, obj):
        return selo_status(obj, "status")


@admin.register(m.Pagamento)
class PagamentoAdmin(BaseAdmin):
    list_display = ["aluno", "plano", "valor_fmt", "data_pagamento", "situacao"]
    list_filter = ["status", "data_pagamento", "matricula__plano"]
    search_fields = ["matricula__aluno__nome", "matricula__aluno__cpf"]
    date_hierarchy = "data_pagamento"
    autocomplete_fields = ["matricula"]
    list_select_related = ["matricula__aluno", "matricula__plano"]
    actions = ["marcar_pago_hoje",
               acao_mudar_status("status", "PENDENTE", "Pendente"),
               acao_mudar_status("status", "ATRASADO", "Atrasado")]

    @admin.display(description="aluno", ordering="matricula__aluno__nome")
    def aluno(self, obj):
        return obj.matricula.aluno

    @admin.display(description="plano", ordering="matricula__plano__nome")
    def plano(self, obj):
        return obj.matricula.plano.nome

    @admin.display(description="valor", ordering="valor")
    def valor_fmt(self, obj):
        return moeda(obj.valor)

    @admin.display(description="status", ordering="status")
    def situacao(self, obj):
        return selo_status(obj, "status")

    @admin.action(description="Marcar selecionados como: Pago hoje")
    def marcar_pago_hoje(self, request, queryset):
        total = queryset.update(status="PAGO", data_pagamento=date.today())
        self.message_user(request, f"{total} pagamento(s) marcado(s) como pago.", messages.SUCCESS)
