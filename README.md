# Gestão de Academia — Python + Django

Sistema web de gerenciamento de academia feito em **Python** com **Django**,
seguindo o Diagrama de Classes do documento *Gestão de Academia* (IFMT – Campus Várzea Grande).

## As 15 entidades (Diagrama de Classes)

| # | Classe | Relacionamentos |
|---|--------|-----------------|
| 1 | Cargo | Cargo 1 — *classifica* — N Funcionário |
| 2 | Funcionário | FK id_cargo |
| 3 | Instrutor | Funcionário 1 — *especializa* — 1 Instrutor |
| 4 | Modalidade | Modalidade 1 — *classifica* — N Turma |
| 5 | Turma | FK id_modalidade, id_instrutor (*ministra*) · N:N com Equipamento (*utiliza*) |
| 6 | Horário | Turma 1 — *possui* — N Horário |
| 7 | Aula | Turma 1 — *gera* — N Aula · Horário 1 — *define* — N Aula |
| 8 | Equipamento | usado pelas Turmas |
| 9 | Endereço | Aluno 1 — *possui* — 1 Endereço |
| 10 | Aluno | FK id_endereco |
| 11 | Plano | Plano 1 — *define* — N Matrícula |
| 12 | Matrícula | Aluno 1 — *realiza* — N Matrícula |
| 13 | Pagamento | Matrícula 1 — *gera* — N Pagamento |
| 14 | Presença | Aluno 1 — *marca* — N · Aula 1 — *registra* — N |
| 15 | Avaliação Física | Aluno 1 — *realiza* — N · Instrutor 1 — *aplica* — N (IMC calculado sozinho) |

Cada entidade tem tela de **listar, buscar, cadastrar, editar e excluir** (CRUD),
e há um **painel** com resumo (alunos, matrículas ativas, receita do mês, turmas, próximas aulas etc.).

## Como rodar

O banco de dados (**SQLite**, arquivo `db.sqlite3`) já vem no repositório com
dados de exemplo, então basta instalar e rodar:

```bash
python -m venv venv
venv\Scripts\activate          # no Windows
pip install -r requirements.txt
python manage.py migrate        # só aplica algo se houver migração nova
python manage.py runserver
```

Depois abra http://127.0.0.1:8000/
(se a porta 8000 estiver ocupada por outro projeto, use `python manage.py runserver 8001`).

Para recriar os dados de exemplo do zero: `python manage.py popular`.

Para usar o painel administrativo do Django (`/admin`), crie um usuário:

```bash
python manage.py createsuperuser
```

## Estrutura

```
gestao_academia/
├── config/                 # configurações do projeto Django
├── academia/               # app principal
│   ├── models.py           # as 15 classes do diagrama
│   ├── registry.py         # configuração das telas de cada entidade
│   ├── views.py            # painel + CRUD
│   ├── urls.py
│   ├── admin.py
│   ├── management/commands/popular.py   # dados de exemplo
│   ├── templates/academia/ # páginas HTML
│   └── static/academia/style.css
├── db.sqlite3              # banco de dados SQLite (com dados de exemplo)
├── manage.py
└── requirements.txt
```
