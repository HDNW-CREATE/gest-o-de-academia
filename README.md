# Gestão de Academia (IronFit)

Sistema web de gerenciamento de academia feito em **Python + Django**, seguindo o
Diagrama de Classes do documento *Gestão de Academia* (IFMT – Campus Várzea Grande,
Programação Orientada a Objetos II).

São **15 entidades**: `Cargo`, `Funcionario`, `Instrutor`, `Modalidade`, `Turma`,
`Horario`, `Aula`, `Equipamento`, `Endereco`, `Aluno`, `Plano`, `Matricula`,
`Pagamento`, `Presenca` e `AvaliacaoFisica`. O diagrama e os relacionamentos estão em
[docs/DIAGRAMA.md](docs/DIAGRAMA.md).

O sistema tem duas áreas, com a mesma tela de entrada (e-mail e senha):

- **Gestão** (`/gestao/`), só para a equipe (`is_staff`): painel com o resumo da academia e
  as telas de **listar, buscar, cadastrar, editar e excluir** (CRUD) das 15 entidades.
  O ADM do Django (`/admin/`) também é só da equipe.
- **Área do Aluno** (`/aluno/`): o aluno vê **só os próprios dados**, sem poder alterar
  nada (a não ser a própria senha): plano, pagamentos, aulas, presenças e avaliações físicas.

O passo a passo de cada tela está no [GUIA.md](GUIA.md).

## Rotas

| Rota | Quem acessa | O que é |
|---|---|---|
| `/` e `/entrar/` | todos | Entrada com e-mail e senha. Quem já entrou é levado para a sua área |
| `/cadastro/` | aluno sem conta | Cria a conta com e-mail e senha e já entra (sem confirmação por e-mail) |
| `/sair/` | quem entrou | Sai da conta (botão **Sair** no menu) |
| `/aluno/` | aluno | Início: plano, status da matrícula, próximo pagamento, presenças do mês, último IMC |
| `/aluno/matricula/` | aluno | Plano, valor mensal, duração, início/fim e status da matrícula |
| `/aluno/pagamentos/` | aluno | Histórico de pagamentos (Pago/Pendente/Atrasado) e total em aberto |
| `/aluno/aulas/` | aluno | Grade semanal das turmas e próximas aulas agendadas |
| `/aluno/presencas/` | aluno | Presenças e faltas, com a contagem do mês |
| `/aluno/avaliacoes/` | aluno | Peso, altura e IMC, com gráfico da evolução |
| `/aluno/meus-dados/` | aluno | Nome, CPF (em parte escondido), nascimento, e-mail e endereço |
| `/aluno/senha/` | aluno | Trocar a senha |
| `/gestao/` | equipe | Painel da academia |
| `/gestao/<cadastro>/` | equipe | CRUD de cada entidade (ex.: `/gestao/alunos/`, `/gestao/pagamentos/novo/`) |
| `/admin/` | equipe | ADM do Django |

Permissões: visitante sem login que abre uma página protegida vai para `/entrar/`; aluno
que tenta abrir `/gestao/` ou `/admin/` volta para a área dele.

### Como funciona a conta do aluno

1. A recepção cadastra o aluno na gestão, **com o e-mail dele**.
2. O aluno abre `/cadastro/`, digita esse e-mail e cria uma senha. Pronto: já entra.
3. Se o e-mail não for de nenhum aluno, aparece *"Procure a recepção para fazer sua
   matrícula"*. Se o aluno já tiver conta, é levado para a tela de entrada.

O login aceita o e-mail com maiúsculas ou minúsculas. O aluno fica ligado à conta pelo campo
`Aluno.usuario`; a equipe vê essa ligação no ADM (cadastro do aluno, seção *Área do Aluno*).

## Contas de teste

O banco `db.sqlite3` do repositório já vem com estas contas (criadas pelo comando `popular`):

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | `admin@ironfit.com` | `IronFit@2026` |
| Aluno (Bruno Costa) | `usuario@gmail.com` | `123` |

Para testar o cadastro, use o e-mail de outro aluno de exemplo, como `mariana@email.com`.

> São senhas só de demonstração. Num uso de verdade, troque a senha do administrador
> (ou apague essa conta) e não deixe senhas no repositório.

## Estrutura

```
gest-o-de-academia/
├── api/index.py                 # entrada do site na Vercel
├── GestaoAcademia/              # pasta do projeto Django
│   ├── GestaoAcademia/          # configurações (settings.py, urls.py, wsgi.py, asgi.py)
│   ├── GestaoAcademiaAPP/       # app
│   │   ├── models.py            # as 15 entidades
│   │   ├── views.py             # painel e CRUD da gestão
│   │   ├── views_aluno.py       # entrada, cadastro e Área do Aluno
│   │   ├── acesso.py            # quem pode abrir cada área (staff / aluno)
│   │   ├── backends.py          # login por e-mail
│   │   ├── forms.py             # formulários de entrada, cadastro e troca de senha
│   │   ├── tests.py             # testes automáticos
│   │   └── templates/academia/  # base.html (gestão), base_aluno.html, aluno/, auth/
│   ├── db.sqlite3               # banco SQLite (já com dados e contas de exemplo)
│   └── manage.py
├── docs/                        # documentação (diagrama de classes)
├── GUIA.md                      # como usar o sistema, tela por tela
├── README.md
├── requirements.txt
└── vercel.json
```

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows (no Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
cd GestaoAcademia
python manage.py migrate
python manage.py runserver
```

Abra http://127.0.0.1:8000/ e entre com uma das contas de teste. Se a porta 8000 estiver
ocupada, use `python manage.py runserver 8001`.

- `python manage.py popular` cria os dados de exemplo (se o banco estiver vazio) e as
  contas de teste (se ainda não existirem).
- Para criar outro administrador: `python manage.py createsuperuser` (informe o e-mail,
  porque é com ele que se entra).
- Testes: `python manage.py test`.

Se o PowerShell bloquear o `activate`, rode antes:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

## Publicação na Vercel (e o aviso sobre o banco)

Na Vercel, `api/index.py` carrega o Django. Sem banco externo, o `db.sqlite3` do
repositório é copiado para `/tmp` quando o servidor liga.

**Atenção:** essa cópia em `/tmp` é temporária. Tudo o que for gravado no site publicado,
inclusive **contas de aluno criadas em `/cadastro/`**, trocas de senha e cadastros feitos
na gestão, **se perde quando o servidor reinicia** (o que a Vercel faz sozinha de tempos em
tempos). O site volta ao conteúdo do `db.sqlite3` do repositório.

Para guardar os dados de verdade, crie um banco Postgres (por exemplo, o da própria Vercel
ou o Neon), configure a variável de ambiente **`DATABASE_URL`** (ou `POSTGRES_URL`) no
projeto da Vercel e rode as migrações nesse banco uma vez:

```bash
DATABASE_URL="postgres://..." python manage.py migrate
DATABASE_URL="postgres://..." python manage.py popular    # opcional: dados e contas de teste
```

Ao ligar, o `api/index.py` já faz isso sozinho: aplica as migrações e garante as contas de
teste (sem apagar nem alterar dados existentes). Para desligar esse passo, defina
`IRONFIT_PREPARAR_BANCO=0` na Vercel.

Outras variáveis úteis em produção: `DJANGO_SECRET_KEY` (uma chave secreta própria) e
`DJANGO_DEBUG=0`.
