# Guia de uso

Como usar o sistema Gestão de Academia (IronFit), tela por tela.

## Menu lateral

O menu é dividido em seções. Clique no nome da seção para abrir ou fechar as opções:

| Seção | Opções |
|---|---|
| 🧍 Alunos | Alunos, Endereços, Avaliações físicas |
| 💰 Financeiro | Planos, Matrículas, Pagamentos |
| 🤸 Aulas | Modalidades, Turmas, Horários, Aulas, Presenças |
| 🏋️ Equipe | Cargos, Funcionários, Instrutores |
| ⚙️ Estrutura | Equipamentos |

A seção da página em que você está já abre sozinha. No celular, o menu fica escondido no
botão ☰ no topo.

## Painel

É a página inicial. Mostra:

- os cards de resumo (alunos, matrículas ativas, receita do mês, presenças de hoje,
  instrutores, turmas, pagamentos pendentes e equipamentos em manutenção); cada card
  leva para a tela correspondente;
- o gráfico da receita dos últimos 6 meses (só conta pagamentos com status **Pago**);
- as matrículas ativas de cada plano;
- as próximas aulas, a grade de horários e os pagamentos em aberto;
- atalhos para cadastrar aluno, matrícula e pagamento.

## Telas de cadastro (CRUD)

Todas as 15 entidades funcionam do mesmo jeito:

- **Listar**: a tabela mostra 15 registros por página. Clique no título de uma coluna
  para ordenar (clique de novo para inverter).
- **Buscar**: digite no campo de busca e clique em *Buscar*.
- **Cadastrar**: botão *+ Cadastrar* no topo da lista.
- **Editar**: botão *Editar* na linha do registro.
- **Excluir**: botão *Excluir* na linha. O sistema pede confirmação. Se outros registros
  dependem daquele (por exemplo, um plano que tem matrículas), a exclusão é bloqueada e
  aparece um aviso.

Os status aparecem em cores: verde (Pago, Ativa, Realizada, Funcionando), amarelo
(Pendente, Trancada, Em manutenção), azul (Agendada) e vermelho (Atrasado, Cancelada,
Quebrado).

## Ordem recomendada para cadastrar

Algumas entidades dependem de outras. Para um cadastro do zero, siga esta ordem:

1. **Cargo** → **Funcionário** → **Instrutor**
2. **Modalidade** e **Equipamento** → **Turma** → **Horário** → **Aula**
3. **Endereço** → **Aluno**
4. **Plano** → **Matrícula** → **Pagamento**
5. **Presença** (precisa de Aula e Aluno) e **Avaliação física** (precisa de Aluno e
   Instrutor; o IMC é calculado sozinho a partir do peso e da altura)

## Admin do Django

O link *Admin Django*, no fim do menu, abre o painel administrativo padrão (`/admin`).
Para entrar, crie um usuário com `python manage.py createsuperuser`.
