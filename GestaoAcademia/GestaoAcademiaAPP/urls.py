from django.urls import path

from . import views, views_aluno

urlpatterns = [
    # ---------- Entrada (aluno e equipe usam a mesma tela) ----------
    path("", views_aluno.entrar, name="inicio"),
    path("entrar/", views_aluno.entrar, name="entrar"),
    path("cadastro/", views_aluno.cadastro, name="cadastro"),
    path("sair/", views_aluno.sair, name="sair"),

    # ---------- Área do Aluno ----------
    path("aluno/", views_aluno.inicio, name="aluno_inicio"),
    path("aluno/matricula/", views_aluno.minha_matricula, name="aluno_matricula"),
    path("aluno/pagamentos/", views_aluno.pagamentos, name="aluno_pagamentos"),
    path("aluno/aulas/", views_aluno.aulas, name="aluno_aulas"),
    path("aluno/presencas/", views_aluno.presencas, name="aluno_presencas"),
    path("aluno/avaliacoes/", views_aluno.avaliacoes, name="aluno_avaliacoes"),
    path("aluno/meus-dados/", views_aluno.meus_dados, name="aluno_dados"),
    path("aluno/senha/", views_aluno.trocar_senha, name="aluno_senha"),

    # ---------- Gestão (só equipe / is_staff) ----------
    path("gestao/", views.painel, name="painel"),
    path("gestao/<slug:slug>/", views.listar, name="listar"),
    path("gestao/<slug:slug>/novo/", views.formulario, name="novo"),
    path("gestao/<slug:slug>/<int:pk>/editar/", views.formulario, name="editar"),
    path("gestao/<slug:slug>/<int:pk>/excluir/", views.excluir, name="excluir"),
]
