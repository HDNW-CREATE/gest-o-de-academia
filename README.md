# Gestão de Academia (IronFit)

Sistema web de gerenciamento de academia feito em **Python + Django**, seguindo o
Diagrama de Classes do documento *Gestão de Academia* (IFMT – Campus Várzea Grande,
Programação Orientada a Objetos II).

São **15 entidades**: `Cargo`, `Funcionario`, `Instrutor`, `Modalidade`, `Turma`,
`Horario`, `Aula`, `Equipamento`, `Endereco`, `Aluno`, `Plano`, `Matricula`,
`Pagamento`, `Presenca` e `AvaliacaoFisica`. O diagrama e os relacionamentos estão em
[docs/DIAGRAMA.md](docs/DIAGRAMA.md).

Cada entidade tem tela de **listar, buscar, cadastrar, editar e excluir** (CRUD).
O **painel** inicial mostra o resumo da academia: alunos, matrículas ativas, receita do
mês (com gráfico dos últimos 6 meses), matrículas por plano, próximas aulas, grade de
horários e pagamentos em aberto.

## Estrutura

```
gest-o-de-academia/
├── GestaoAcademia/              # pasta do projeto Django
│   ├── GestaoAcademia/          # configurações (settings.py, urls.py, wsgi.py, asgi.py)
│   ├── GestaoAcademiaAPP/       # app: models, views, urls, templates, static, admin
│   ├── db.sqlite3               # banco de dados SQLite (já com dados de exemplo)
│   └── manage.py
├── docs/                        # documentação (diagrama de classes)
├── GUIA.md                      # como usar o sistema, tela por tela
├── PYTHONANYWHERE.md            # como publicar na internet (PythonAnywhere)
├── README.md
└── requirements.txt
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

Abra http://127.0.0.1:8000/. Se a porta 8000 estiver ocupada por outro projeto, use
`python manage.py runserver 8001`.

- O banco `db.sqlite3` já vem com dados de exemplo. Para recriá-los do zero:
  `python manage.py popular`.
- Para entrar no `/admin`, crie um usuário: `python manage.py createsuperuser`.

Se o PowerShell bloquear o `activate`, rode antes:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.
