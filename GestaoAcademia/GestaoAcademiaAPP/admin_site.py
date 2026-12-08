"""
Site do ADM (/admin/) personalizado para a academia.

- Menu agrupado pelas mesmas áreas do sistema (Alunos, Financeiro, Aulas, Equipe, Estrutura).
- Página inicial com números do dia, ações rápidas e o que precisa de atenção.
"""
from datetime import date

from django.contrib import admin, messages
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.views import redirect_to_login
from django.db.models import Sum
from django.shortcuts import redirect
from django.urls import NoReverseMatch, reverse

from .registry import ENTIDADES, ICONES_GRUPO

GRUPO_ACESSO = "Acesso ao sistema"


class AcademiaAdminSite(admin.AdminSite):
    site_header = "IronFit · ADM"
    site_title = "IronFit ADM"
    index_title = "Painel do administrador"
    index_template = "admin/academia_index.html"

    # ------------------------------------------------------------------
    # Login: todos entram pela tela única /entrar/ (e-mail e senha).
    # Aluno logado que tenta abrir o ADM volta para a área dele.
    # ------------------------------------------------------------------
    def login(self, request, extra_context=None):
        user = request.user
        if user.is_authenticated and not user.is_staff:
            messages.error(request, "Essa área é só para a equipe da academia.")
            return redirect("aluno_inicio")
        if not user.is_authenticated:
            destino = request.GET.get(REDIRECT_FIELD_NAME) or reverse("admin:index", current_app=self.name)
            return redirect_to_login(destino, reverse("entrar"))
        return super().login(request, extra_context)

    # ------------------------------------------------------------------
    # Menu agrupado por área (usado na página inicial e no menu lateral)
    # ------------------------------------------------------------------
    def get_app_list(self, request, app_label=None):
        app_list = super().get_app_list(request, app_label)
        if app_label:  # página de um app específico: mantém o padrão do Django
            return app_list

        # model -> (grupo, ícone, posição no registry)
        info = {}
        for pos, cfg in enumerate(ENTIDADES.values()):
            info[cfg["model"]] = (cfg["grupo"], cfg["icone"], pos)

        grupos = {}
        for app in app_list:
            for m in app["models"]:
                icone_acesso = {"User": "👤", "Group": "🛡️"}.get(m["object_name"], "🔐")
                grupo, icone, pos = info.get(m["model"], (GRUPO_ACESSO, icone_acesso, 999))
                m["icone"] = icone
                m["pos"] = pos
                g = grupos.setdefault(grupo, {
                    "name": grupo,
                    "icone": ICONES_GRUPO.get(grupo, "🔐"),
                    "app_label": app["app_label"],
                    "app_url": app["app_url"],
                    "has_module_perms": app["has_module_perms"],
                    "models": [],
                })
                g["models"].append(m)

        ordem = list(ICONES_GRUPO) + [GRUPO_ACESSO]
        resultado = sorted(grupos.values(), key=lambda g: ordem.index(g["name"]) if g["name"] in ordem else 99)
        for g in resultado:
            g["models"].sort(key=lambda m: (m["pos"], m["name"]))
        return resultado

    # ------------------------------------------------------------------
    # Página inicial
    # ------------------------------------------------------------------
    def _url(self, nome, *args):
        try:
            return reverse(f"admin:{nome}", args=args, current_app=self.name)
        except NoReverseMatch:
            return None

    def index(self, request, extra_context=None):
        from .models import (Aluno, Aula, Equipamento, Matricula, Pagamento)
        from .views import moeda

        hoje = date.today()
        app_list = self.get_app_list(request)

        # contagem de registros em cada cadastro
        for grupo in app_list:
            for m in grupo["models"]:
                try:
                    m["total"] = m["model"]._default_manager.count()
                except Exception:
                    m["total"] = None

        em_aberto = Pagamento.objects.exclude(status="PAGO")
        receita_mes = (Pagamento.objects.filter(status="PAGO", data_pagamento__year=hoje.year,
                                                data_pagamento__month=hoje.month)
                       .aggregate(t=Sum("valor"))["t"] or 0)
        changelist = lambda model, filtro="": (self._url(f"academia_{model}_changelist") or "") + filtro

        indicadores = [
            {"rotulo": "Alunos", "valor": Aluno.objects.count(), "icone": "🧍",
             "url": changelist("aluno")},
            {"rotulo": "Matrículas ativas", "valor": Matricula.objects.filter(status="ATIVA").count(),
             "icone": "📝", "url": changelist("matricula", "?status__exact=ATIVA")},
            {"rotulo": "Recebido no mês", "valor": moeda(receita_mes), "icone": "💰",
             "url": changelist("pagamento", "?status__exact=PAGO")},
            {"rotulo": "Pagamentos em aberto", "valor": em_aberto.count(), "icone": "⏳",
             "url": changelist("pagamento", "?status__in=PENDENTE,ATRASADO"),
             "alerta": em_aberto.exists()},
            {"rotulo": "Aulas hoje", "valor": Aula.objects.filter(data=hoje).count(), "icone": "🤸",
             "url": changelist("aula", f"?data__exact={hoje:%Y-%m-%d}")},
            {"rotulo": "Equipamentos com problema",
             "valor": Equipamento.objects.exclude(status_manutencao="OK").count(), "icone": "🛠️",
             "url": changelist("equipamento", "?status_manutencao__in=MANUTENCAO,QUEBRADO"),
             "alerta": Equipamento.objects.exclude(status_manutencao="OK").exists()},
        ]

        acoes = [
            ("➕", "Novo aluno", "academia_aluno_add"),
            ("📝", "Nova matrícula", "academia_matricula_add"),
            ("💵", "Registrar pagamento", "academia_pagamento_add"),
            ("📅", "Agendar aula", "academia_aula_add"),
            ("✅", "Lançar presença", "academia_presenca_add"),
            ("📏", "Nova avaliação física", "academia_avaliacaofisica_add"),
        ]
        acoes_rapidas = [{"icone": i, "rotulo": r, "url": self._url(n)} for i, r, n in acoes]
        acoes_rapidas = [a for a in acoes_rapidas if a["url"]]

        pendentes = []
        for p in em_aberto.select_related("matricula__aluno").order_by("data_pagamento")[:6]:
            pendentes.append({
                "aluno": p.matricula.aluno.nome, "valor": moeda(p.valor),
                "data": p.data_pagamento, "status": p.get_status_display(),
                "atrasado": p.status == "ATRASADO",
                "url": self._url("academia_pagamento_change", p.pk),
            })

        equipamentos = [
            {"nome": e.nome, "status": e.get_status_manutencao_display(),
             "quebrado": e.status_manutencao == "QUEBRADO",
             "url": self._url("academia_equipamento_change", e.pk)}
            for e in Equipamento.objects.exclude(status_manutencao="OK")[:6]
        ]

        proximas = [
            {"texto": str(a.turma), "data": a.data, "hora": a.horario.hora_inicio,
             "url": self._url("academia_aula_change", a.pk)}
            for a in Aula.objects.filter(data__gte=hoje, status="AGENDADA")
                                 .select_related("turma", "horario").order_by("data", "horario__hora_inicio")[:6]
        ]

        contexto = {
            "app_list": app_list,
            "hoje": hoje,
            "indicadores": indicadores,
            "acoes_rapidas": acoes_rapidas,
            "pendentes": pendentes,
            "equipamentos": equipamentos,
            "proximas": proximas,
            **(extra_context or {}),
        }
        return super().index(request, contexto)
