"""
Quem pode abrir cada parte do sistema.

- Gestão (/gestao/) e ADM (/admin/): só usuários da equipe (is_staff).
- Área do Aluno (/aluno/): só usuários ligados a um Aluno.
- Visitante sem login vai para a tela de entrada (/entrar/).
"""
from functools import wraps

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.urls import reverse

from .models import Aluno


def aluno_do_usuario(user):
    if not user.is_authenticated:
        return None
    return Aluno.objects.filter(usuario=user).select_related("endereco").first()


def destino_do_usuario(user):
    """Para onde mandar o usuário depois de entrar: equipe -> gestão, aluno -> área do aluno."""
    if user.is_staff:
        return reverse("painel")
    return reverse("aluno_inicio")


def staff_required(view):
    @wraps(view)
    def _view(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not user.is_staff:
            messages.error(request, "Essa área é só para a equipe da academia.")
            return redirect("aluno_inicio")
        return view(request, *args, **kwargs)
    return _view


def aluno_required(view):
    @wraps(view)
    def _view(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        aluno = aluno_do_usuario(user)
        if aluno is None:
            if user.is_staff:
                return redirect("painel")
            # conta sem aluno (ex.: o aluno foi excluído pela academia)
            logout(request)
            messages.error(request, "Sua conta não está ligada a nenhum aluno. Procure a recepção.")
            return redirect("entrar")
        request.aluno = aluno
        return view(request, *args, **kwargs)
    return _view
