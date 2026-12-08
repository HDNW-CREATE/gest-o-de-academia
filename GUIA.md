# Guia de uso

Como usar o sistema Gestão de Academia (IronFit), tela por tela.

## Contas de teste

| Perfil | E-mail | Senha | Vai para |
|---|---|---|---|
| Administrador | `admin@ironfit.com` | `IronFit@2026` | Gestão (`/gestao/`) |
| Aluno (Bruno Costa) | `bruno@email.com` | `Aluno@2026` | Área do Aluno (`/aluno/`) |

São senhas só de demonstração (não são senhas reais de ninguém). Para testar o cadastro
de um aluno novo, use o e-mail de outro aluno de exemplo, como `mariana@email.com`,
`pedro@email.com`, `larissa@email.com` ou `gabriel@email.com`.

> No site publicado na Vercel sem Postgres, contas criadas e senhas trocadas somem quando o
> servidor reinicia. Veja o aviso no [README.md](README.md#publicação-na-vercel-e-o-aviso-sobre-o-banco).

## Entrar, criar conta e sair

- **Entrar** (`/` ou `/entrar/`): digite o e-mail e a senha. A equipe vai para a Gestão e o
  aluno vai para a Área do Aluno. Se o e-mail ou a senha estiverem errados, aparece só
  *"E-mail ou senha incorretos"* (por segurança, o sistema não diz qual dos dois errou).
- **Criar conta** (`/cadastro/`), só para alunos:
  1. a recepção precisa ter cadastrado o aluno na Gestão **com o e-mail dele**;
  2. o aluno digita esse e-mail, cria a senha e confirma;
  3. pronto, já entra. Não tem e-mail de confirmação, código nem aprovação.

  Se o e-mail não for de nenhum aluno: *"Procure a recepção para fazer sua matrícula"*.
  Se o aluno já tiver conta, o sistema leva para a tela de entrada.
  A senha precisa ter pelo menos 8 caracteres, não pode ser só números nem muito comum.
- **Sair**: botão *Sair* no fim do menu lateral (no celular, abra o menu ☰).

## Área do Aluno

O aluno vê **apenas os próprios dados** e não altera nada (só a senha). Para corrigir
algum dado, ele fala com a recepção. No celular, os atalhos principais ficam numa barra no
rodapé; as outras páginas estão no menu ☰.

| Página | O que mostra |
|---|---|
| 🏠 Início | Saudação, plano atual, status da matrícula, próximo pagamento ou valor em aberto, presenças do mês, último IMC e próximas aulas |
| 📝 Matrícula e plano | Plano, valor mensal, duração, data de início e fim, status, andamento do plano e histórico de matrículas |
| 💰 Pagamentos | Histórico com selo Pago (verde), Pendente (amarelo) ou Atrasado (vermelho), total em aberto e total já pago |
| 🤸 Aulas e horários | Grade da semana (o dia de hoje fica destacado) e as próximas aulas agendadas |
| ✅ Presenças | Lista das aulas com Presente/Falta, presenças e faltas do mês e frequência geral |
| 📏 Avaliações físicas | Peso, altura, IMC e classificação de cada avaliação, gráfico da evolução do peso e do IMC |
| 🧍 Meus dados | Nome, CPF (só uma parte aparece), nascimento, e-mail e endereço |
| 🔒 Trocar senha | Pede a senha atual e a nova senha duas vezes |

O **próximo pagamento** mostra o pagamento em aberto mais antigo; se estiver tudo pago, mostra
a data prevista (um mês depois do último pagamento) com o valor do plano.

O **Iron** (o macaco no canto da tela) também está na Área do Aluno: escreva, por exemplo,
*"meus pagamentos"*, *"horário das aulas"* ou *"meu IMC"* e ele abre a página certa.

## Gestão (equipe)

Só usuários da equipe (marcados como *membro da equipe* / `is_staff`) entram na Gestão e no
ADM. Se um aluno tentar abrir essas páginas, volta para a Área do Aluno.

### Menu lateral

O menu é dividido em seções. Clique no nome da seção para abrir ou fechar as opções:

| Seção | Opções |
|---|---|
| 🧍 Alunos | Alunos, Endereços, Avaliações físicas |
| 💰 Financeiro | Planos, Matrículas, Pagamentos |
| 🤸 Aulas | Modalidades, Turmas, Horários, Aulas, Presenças |
| 🏋️ Equipe | Cargos, Funcionários, Instrutores |
| ⚙️ Estrutura | Equipamentos |

A seção da página em que você está já abre sozinha. No celular, o menu fica escondido no
botão ☰ no topo. No fim do menu ficam o link do ADM, o nome de quem entrou e o botão Sair.

### Painel (`/gestao/`)

Mostra:

- os cards de resumo (alunos, matrículas ativas, receita do mês, presenças de hoje,
  instrutores, turmas, pagamentos pendentes e equipamentos em manutenção); cada card
  leva para a tela correspondente;
- o gráfico da receita dos últimos 6 meses (só conta pagamentos com status **Pago**);
- as matrículas ativas de cada plano;
- as próximas aulas, a grade de horários e os pagamentos em aberto;
- atalhos para cadastrar aluno, matrícula e pagamento.

### Telas de cadastro (CRUD)

Todas as 15 entidades funcionam do mesmo jeito (endereços `/gestao/alunos/`,
`/gestao/pagamentos/`, etc.):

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

**Importante:** cadastre o aluno sempre com o e-mail certo. É com esse e-mail que ele cria a
conta da Área do Aluno.

### Ordem recomendada para cadastrar

Algumas entidades dependem de outras. Para um cadastro do zero, siga esta ordem:

1. **Cargo** → **Funcionário** → **Instrutor**
2. **Modalidade** e **Equipamento** → **Turma** → **Horário** → **Aula**
3. **Endereço** → **Aluno**
4. **Plano** → **Matrícula** → **Pagamento**
5. **Presença** (precisa de Aula e Aluno) e **Avaliação física** (precisa de Aluno e
   Instrutor; o IMC é calculado sozinho a partir do peso e da altura)

### ADM do Django (`/admin/`)

O link *ADM*, no fim do menu da Gestão, abre o painel administrativo do Django. Ele usa a
mesma entrada por e-mail e senha. Para criar outro administrador:
`python manage.py createsuperuser` (informe o e-mail). No ADM, a ficha de cada aluno mostra,
na seção *Área do Aluno*, se ele já criou a conta.
