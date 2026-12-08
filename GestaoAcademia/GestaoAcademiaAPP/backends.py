"""
Login por e-mail.

O usuário digita o e-mail (maiúsculas/minúsculas tanto faz) e a senha. Se não achar
pelo e-mail, tenta pelo nome de usuário, para não quebrar contas antigas criadas com
"createsuperuser".
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, email=None, **kwargs):
        identificador = (email or username or "").strip()
        if not identificador or password is None:
            return None

        User = get_user_model()
        candidatos = list(User._default_manager.filter(email__iexact=identificador).order_by("pk"))
        if not candidatos:
            candidatos = list(User._default_manager.filter(username__iexact=identificador))

        if not candidatos:
            # roda o hash mesmo assim, para o tempo de resposta não revelar se o e-mail existe
            User().set_password(password)
            return None

        for usuario in candidatos:
            if usuario.check_password(password) and self.user_can_authenticate(usuario):
                return usuario
        return None
