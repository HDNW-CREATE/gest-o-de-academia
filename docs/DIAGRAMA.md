# Diagrama de Classes

As 15 entidades do sistema, conforme o documento *Gestão de Academia* (IFMT – Campus
Várzea Grande). Cada uma é uma classe em
[GestaoAcademia/GestaoAcademiaAPP/models.py](../GestaoAcademia/GestaoAcademiaAPP/models.py)
e vira uma tabela no banco `db.sqlite3` (prefixo `academia_`).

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

```mermaid
erDiagram
    CARGO ||--o{ FUNCIONARIO : classifica
    FUNCIONARIO ||--|| INSTRUTOR : especializa
    MODALIDADE ||--o{ TURMA : classifica
    INSTRUTOR ||--o{ TURMA : ministra
    TURMA }o--o{ EQUIPAMENTO : utiliza
    TURMA ||--o{ HORARIO : possui
    TURMA ||--o{ AULA : gera
    HORARIO ||--o{ AULA : define
    ENDERECO ||--|| ALUNO : possui
    PLANO ||--o{ MATRICULA : define
    ALUNO ||--o{ MATRICULA : realiza
    MATRICULA ||--o{ PAGAMENTO : gera
    ALUNO ||--o{ PRESENCA : marca
    AULA ||--o{ PRESENCA : registra
    ALUNO ||--o{ AVALIACAO_FISICA : realiza
    INSTRUTOR ||--o{ AVALIACAO_FISICA : aplica
```
