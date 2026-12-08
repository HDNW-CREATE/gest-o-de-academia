"""Formulários de entrada, cadastro do aluno e troca de senha."""
from django import forms
from django.contrib.auth import authenticate, get_user_model, password_validation
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models import Q

from .models import Aluno

ERRO_LOGIN = "E-mail ou senha incorretos."


def _campo_email(**attrs):
    return forms.EmailField(
        label="E-mail", max_length=254,
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "seu@email.com",
                                       "autofocus": True, **attrs}),
        error_messages={"required": "Digite seu e-mail.", "invalid": "Digite um e-mail válido."},
    )


def _campo_senha(label, autocomplete, **kwargs):
    return forms.CharField(
        label=label, strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": autocomplete}),
        error_messages={"required": "Digite a senha."}, **kwargs,
    )


class EntrarForm(forms.Form):
    email = _campo_email()
    senha = _campo_senha("Senha", "current-password")

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        dados = super().clean()
        email, senha = dados.get("email"), dados.get("senha")
        if email and senha:
            self.user = authenticate(self.request, email=email, password=senha)
            if self.user is None:
                raise forms.ValidationError(ERRO_LOGIN, code="login_invalido")
        return dados


class CadastroForm(forms.Form):
    """Cadastro do aluno: só aceita o e-mail de um aluno já matriculado pela academia."""
    email = _campo_email()
    senha1 = _campo_senha("Crie uma senha", "new-password",
                          help_text="Mínimo de 8 caracteres, sem ser só números.")
    senha2 = _campo_senha("Confirme a senha", "new-password")

    def __init__(self, *args, **kwargs):
        self.aluno = None
        self.ja_tem_conta = False
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        alunos = list(Aluno.objects.filter(email__iexact=email).order_by("pk"))
        if not alunos:
            raise forms.ValidationError(
                "Não encontramos um aluno com esse e-mail. Procure a recepção para fazer sua matrícula.",
                code="sem_aluno")

        User = get_user_model()
        conta_existente = User._default_manager.filter(Q(email__iexact=email) | Q(username__iexact=email)).exists()
        sem_conta = [a for a in alunos if a.usuario_id is None]
        if conta_existente or not sem_conta:
            self.ja_tem_conta = True
            raise forms.ValidationError("Você já tem uma conta. Entre com seu e-mail e senha.", code="ja_tem_conta")

        self.aluno = sem_conta[0]
        return email

    def clean(self):
        dados = super().clean()
        s1, s2 = dados.get("senha1"), dados.get("senha2")
        if s1 and s2 and s1 != s2:
            self.add_error("senha2", "As senhas não são iguais.")
        elif s1 and self.aluno:
            User = get_user_model()
            provisorio = User(username=dados["email"], email=dados["email"], first_name=self.aluno.nome)
            try:
                password_validation.validate_password(s1, provisorio)
            except forms.ValidationError as erro:
                self.add_error("senha1", erro)
        return dados


class TrocarSenhaForm(PasswordChangeForm):
    """Troca de senha com rótulos mais simples."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Senha atual"
        self.fields["new_password1"].label = "Nova senha"
        self.fields["new_password1"].help_text = "Mínimo de 8 caracteres, sem ser só números."
        self.fields["new_password2"].label = "Confirme a nova senha"
        self.fields["old_password"].widget.attrs.pop("autofocus", None)
