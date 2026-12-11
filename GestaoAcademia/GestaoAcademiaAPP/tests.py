"""
Testes do login por e-mail, do cadastro do aluno e das permissões.

Rodar:  python manage.py test
"""
from datetime import date, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import (Aluno, Aula, AvaliacaoFisica, Cargo, Endereco, Funcionario, Horario,
                     Instrutor, Matricula, Modalidade, Pagamento, Plano, Presenca, Turma)

User = get_user_model()
SENHA = "Treino@Forte2026"


def criar_aluno(nome, email, cpf):
    end = Endereco.objects.create(logradouro="Rua A, 1", bairro="Centro", cidade="Várzea Grande", estado="MT")
    return Aluno.objects.create(nome=nome, cpf=cpf, data_nascimento=date(2000, 1, 1), email=email, endereco=end)


def criar_conta(aluno, senha=SENHA):
    aluno.usuario = User.objects.create_user(username=aluno.email.lower(), email=aluno.email.lower(), password=senha)
    aluno.save()
    return aluno.usuario


class BaseTeste(TestCase):
    @classmethod
    def setUpTestData(cls):
        hoje = date.today()
        cls.ana = criar_aluno("Ana Souza", "Ana@Email.com", "111.111.111-11")
        cls.beto = criar_aluno("Beto Lima", "beto@email.com", "222.222.222-22")

        plano_ana = Plano.objects.create(nome="Plano Ouro Ana", valor_mensal=Decimal("120.00"), duracao_meses=6)
        plano_beto = Plano.objects.create(nome="Plano Prata Beto", valor_mensal=Decimal("80.00"), duracao_meses=1)
        mat_ana = Matricula.objects.create(aluno=cls.ana, plano=plano_ana, data_inicio=hoje - timedelta(days=10),
                                           data_fim=hoje + timedelta(days=170))
        mat_beto = Matricula.objects.create(aluno=cls.beto, plano=plano_beto, data_inicio=hoje - timedelta(days=10))
        Pagamento.objects.create(matricula=mat_ana, valor=Decimal("120.00"), data_pagamento=hoje, status="PAGO")
        Pagamento.objects.create(matricula=mat_beto, valor=Decimal("987.65"), data_pagamento=hoje, status="ATRASADO")

        cargo = Cargo.objects.create(nome="Instrutor")
        func = Funcionario.objects.create(nome="Carla Instrutora", cpf="999.999.999-99", cargo=cargo)
        instrutor = Instrutor.objects.create(funcionario=func, especialidade="Musculação", registro_profissional="1-G/MT")
        turma = Turma.objects.create(modalidade=Modalidade.objects.create(nome="Spinning"), instrutor=instrutor,
                                     nome="Spinning Manhã", capacidade_maxima=10)
        horario = Horario.objects.create(turma=turma, dia_semana="SEG", hora_inicio=time(7), hora_fim=time(8))
        aula = Aula.objects.create(turma=turma, horario=horario, data=hoje, status="REALIZADA")
        Aula.objects.create(turma=turma, horario=horario, data=hoje + timedelta(days=7), status="AGENDADA")
        Presenca.objects.create(aula=aula, aluno=cls.ana, presente=True)
        Presenca.objects.create(aula=aula, aluno=cls.beto, presente=False)
        AvaliacaoFisica.objects.create(aluno=cls.ana, instrutor=instrutor, data_avaliacao=hoje,
                                       peso=Decimal("61.30"), altura=Decimal("1.65"))
        AvaliacaoFisica.objects.create(aluno=cls.beto, instrutor=instrutor, data_avaliacao=hoje,
                                       peso=Decimal("97.40"), altura=Decimal("1.80"))

        cls.user_ana = criar_conta(cls.ana)
        cls.user_beto = criar_conta(cls.beto)
        cls.staff = User.objects.create_user(username="gerente@ironfit.com", email="gerente@ironfit.com",
                                             password=SENHA, is_staff=True, is_superuser=True)


class LoginTeste(BaseTeste):
    def test_login_por_email_leva_aluno_para_area_do_aluno(self):
        resp = self.client.post(reverse("entrar"), {"email": "ana@email.com", "senha": SENHA})
        self.assertRedirects(resp, reverse("aluno_inicio"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user_ana.pk)

    def test_login_ignora_maiusculas_no_email(self):
        resp = self.client.post(reverse("entrar"), {"email": "ANA@EMAIL.COM", "senha": SENHA})
        self.assertRedirects(resp, reverse("aluno_inicio"))

    def test_login_staff_vai_para_gestao(self):
        resp = self.client.post(reverse("entrar"), {"email": "gerente@ironfit.com", "senha": SENHA})
        self.assertRedirects(resp, reverse("painel"))

    def test_senha_errada_mostra_mensagem_generica(self):
        resp = self.client.post(reverse("entrar"), {"email": "ana@email.com", "senha": "errada123"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "E-mail ou senha incorretos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_email_inexistente_mostra_a_mesma_mensagem(self):
        resp = self.client.post(reverse("entrar"), {"email": "ninguem@email.com", "senha": SENHA})
        self.assertContains(resp, "E-mail ou senha incorretos.")

    def test_raiz_mostra_entrada_e_redireciona_quem_ja_entrou(self):
        self.assertContains(self.client.get("/"), "Entrar")
        self.client.force_login(self.user_ana)
        self.assertRedirects(self.client.get("/"), reverse("aluno_inicio"))
        self.client.force_login(self.staff)
        self.assertRedirects(self.client.get("/"), reverse("painel"))

    def test_next_seguro_e_respeitado_e_externo_e_ignorado(self):
        resp = self.client.post(reverse("entrar") + "?next=/aluno/pagamentos/",
                                {"email": "ana@email.com", "senha": SENHA, "next": "/aluno/pagamentos/"})
        self.assertRedirects(resp, reverse("aluno_pagamentos"))
        self.client.logout()
        resp = self.client.post(reverse("entrar"), {"email": "ana@email.com", "senha": SENHA,
                                                    "next": "https://site-malicioso.com/"})
        self.assertRedirects(resp, reverse("aluno_inicio"))

    def test_sair(self):
        self.client.force_login(self.user_ana)
        resp = self.client.post(reverse("sair"))
        self.assertRedirects(resp, reverse("entrar"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)


class CadastroTeste(BaseTeste):
    def setUp(self):
        self.carla = criar_aluno("Carla Dias", "carla@email.com", "333.333.333-33")

    def test_cadastro_sem_confirmacao_ja_entra_logado(self):
        resp = self.client.post(reverse("cadastro"), {
            "email": "Carla@Email.com", "senha1": SENHA, "senha2": SENHA})
        self.assertRedirects(resp, reverse("aluno_inicio"))
        self.carla.refresh_from_db()
        self.assertIsNotNone(self.carla.usuario)
        self.assertEqual(self.carla.usuario.email, "carla@email.com")
        self.assertTrue(self.carla.usuario.is_active)
        self.assertFalse(self.carla.usuario.is_staff)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.carla.usuario.pk)
        # e consegue entrar de novo depois de sair
        self.client.logout()
        self.assertTrue(self.client.login(email="carla@email.com", password=SENHA))

    def test_cadastro_com_email_que_nao_e_de_aluno_e_recusado(self):
        resp = self.client.post(reverse("cadastro"), {
            "email": "desconhecido@email.com", "senha1": SENHA, "senha2": SENHA})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Procure a recepção para fazer sua matrícula")
        self.assertFalse(User.objects.filter(email="desconhecido@email.com").exists())

    def test_cadastro_de_quem_ja_tem_conta_vai_para_entrada(self):
        resp = self.client.post(reverse("cadastro"), {
            "email": "ana@email.com", "senha1": SENHA, "senha2": SENHA}, follow=True)
        self.assertRedirects(resp, reverse("entrar"), fetch_redirect_response=False)
        self.assertContains(resp, "Você já tem uma conta")
        self.assertEqual(User.objects.filter(email__iexact="ana@email.com").count(), 1)

    def test_senhas_diferentes_sao_recusadas(self):
        resp = self.client.post(reverse("cadastro"), {
            "email": "carla@email.com", "senha1": SENHA, "senha2": SENHA + "x"})
        self.assertContains(resp, "As senhas não são iguais.")
        self.carla.refresh_from_db()
        self.assertIsNone(self.carla.usuario)

    def test_senha_fraca_e_recusada(self):
        resp = self.client.post(reverse("cadastro"), {"email": "carla@email.com", "senha1": "123", "senha2": "123"})
        self.assertEqual(resp.status_code, 200)
        self.carla.refresh_from_db()
        self.assertIsNone(self.carla.usuario)


class AreaDoAlunoTeste(BaseTeste):
    PAGINAS = ["aluno_inicio", "aluno_matricula", "aluno_pagamentos", "aluno_aulas",
               "aluno_presencas", "aluno_avaliacoes", "aluno_dados", "aluno_senha"]

    def test_todas_as_paginas_abrem(self):
        self.client.force_login(self.user_ana)
        for nome in self.PAGINAS:
            with self.subTest(pagina=nome):
                self.assertEqual(self.client.get(reverse(nome)).status_code, 200)

    def test_aluno_so_ve_os_proprios_dados(self):
        self.client.force_login(self.user_ana)
        paginas = "".join(self.client.get(reverse(n)).content.decode() for n in self.PAGINAS)
        self.assertIn("Ana", paginas)
        self.assertIn("Plano Ouro Ana", paginas)
        # nada do Beto aparece para a Ana
        self.assertNotIn("Beto", paginas)
        self.assertNotIn("Plano Prata Beto", paginas)
        self.assertNotIn("987,65", paginas)
        self.assertNotIn("97,4", paginas)
        self.assertNotIn("222.222", paginas)

    def test_cpf_aparece_mascarado(self):
        self.client.force_login(self.user_ana)
        resp = self.client.get(reverse("aluno_dados"))
        self.assertContains(resp, "***.111.111-**")
        self.assertNotContains(resp, "111.111.111-11")

    def test_visitante_vai_para_entrada(self):
        for nome in self.PAGINAS:
            with self.subTest(pagina=nome):
                resp = self.client.get(reverse(nome))
                self.assertRedirects(resp, reverse("entrar") + "?next=" + reverse(nome))

    def test_trocar_senha(self):
        self.client.force_login(self.user_ana)
        nova = "NovaSenha@Forte99"
        resp = self.client.post(reverse("aluno_senha"), {
            "old_password": SENHA, "new_password1": nova, "new_password2": nova})
        self.assertRedirects(resp, reverse("aluno_dados"))
        # continua logada e a nova senha funciona
        self.assertEqual(self.client.get(reverse("aluno_inicio")).status_code, 200)
        self.client.logout()
        self.assertTrue(self.client.login(email="ana@email.com", password=nova))


class GestaoTeste(BaseTeste):
    def test_aluno_e_bloqueado_na_gestao(self):
        self.client.force_login(self.user_ana)
        for url in [reverse("painel"), reverse("listar", args=["alunos"]),
                    reverse("novo", args=["alunos"]), reverse("editar", args=["alunos", self.beto.pk]),
                    reverse("excluir", args=["alunos", self.beto.pk])]:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), reverse("aluno_inicio"))
        # e não consegue excluir nada
        self.client.post(reverse("excluir", args=["alunos", self.beto.pk]))
        self.assertTrue(Aluno.objects.filter(pk=self.beto.pk).exists())

    def test_aluno_e_bloqueado_no_admin(self):
        self.client.force_login(self.user_ana)
        resp = self.client.get("/admin/", follow=True)
        self.assertRedirects(resp, reverse("aluno_inicio"))

    def test_visitante_vai_para_entrada(self):
        resp = self.client.get(reverse("painel"))
        self.assertRedirects(resp, reverse("entrar") + "?next=" + reverse("painel"))
        resp = self.client.get("/admin/", follow=True)
        self.assertEqual(resp.request["PATH_INFO"], reverse("entrar"))

    def test_staff_acessa_gestao(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("painel")).status_code, 200)
        for slug in ["alunos", "matriculas", "pagamentos", "aulas", "avaliacoes", "equipamentos"]:
            with self.subTest(slug=slug):
                self.assertEqual(self.client.get(reverse("listar", args=[slug])).status_code, 200)
                self.assertEqual(self.client.get(reverse("novo", args=[slug])).status_code, 200)
        self.assertEqual(self.client.get(reverse("editar", args=["alunos", self.ana.pk])).status_code, 200)
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_formulario_de_aluno_nao_mostra_conta_de_acesso(self):
        self.client.force_login(self.staff)
        resp = self.client.get(reverse("novo", args=["alunos"]))
        self.assertNotContains(resp, 'name="usuario"')


class CsrfTests(TestCase):
    """Formulário com código CSRF antigo: volta para a tela com aviso, sem erro 403."""

    def setUp(self):
        from django.test import Client
        self.client = Client(enforce_csrf_checks=True)

    def test_tela_de_login_nao_fica_em_cache(self):
        resp = self.client.get(reverse("entrar"))
        self.assertIn("no-store", resp["Cache-Control"])

    def test_token_antigo_volta_para_o_login(self):
        self.client.get(reverse("entrar"))  # recebe o cookie csrftoken
        resp = self.client.post(reverse("entrar"), {
            "email": "x@x.com", "senha": "123", "csrfmiddlewaretoken": "a" * 64,
        })
        self.assertRedirects(resp, reverse("entrar"), fetch_redirect_response=False)
        pagina = self.client.get(reverse("entrar"))
        self.assertContains(pagina, "A página tinha expirado")

    def test_token_atual_funciona(self):
        pagina = self.client.get(reverse("entrar"))
        token = pagina.context["csrf_token"]
        resp = self.client.post(reverse("entrar"), {
            "email": "x@x.com", "senha": "errada", "csrfmiddlewaretoken": str(token),
        })
        self.assertEqual(resp.status_code, 200)
