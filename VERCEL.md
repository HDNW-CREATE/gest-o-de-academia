# Publicar na Vercel

O sistema roda na Vercel com um banco **Postgres** (Neon, grátis), porque a Vercel não
guarda arquivos: o `db.sqlite3` lá seria só leitura e os cadastros se perderiam.

No seu computador nada muda: sem a variável `DATABASE_URL`, o projeto continua usando o
`db.sqlite3`.

## O que já está pronto no código

| Arquivo | Para quê |
|---|---|
| `api/index.py` | ponto de entrada: a Vercel roda este arquivo, que carrega o Django |
| `vercel.json` | manda todas as URLs do site para `api/index.py` |
| `.vercelignore` | não envia `.venv`, caches e afins |
| `requirements.txt` | Django + `whitenoise` (CSS/imagens) + `dj-database-url` e `psycopg` (Postgres) |
| `settings.py` | lê `DATABASE_URL`, libera `*.vercel.app` e serve os arquivos estáticos |

## Passo a passo

### 1. Criar o projeto
1. Entre em https://vercel.com e faça login **com o GitHub**.
2. **Add New… → Project** e importe o repositório `gest-o-de-academia`.
3. Não mude nada (Root Directory fica na raiz) e clique em **Deploy**.
   O primeiro deploy pode dar erro de banco — normal, o banco ainda não existe.

### 2. Criar o banco Postgres
1. No projeto, abra a aba **Storage → Create Database → Neon (Serverless Postgres)**.
2. Escolha a região mais próxima (ex.: São Paulo, `gru1`) e o plano gratuito.
3. Em **Connect Project**, marque o projeto e os ambientes (Production, Preview, Development).
   Isso cria a variável `DATABASE_URL` sozinho.

### 3. Variáveis de ambiente
Em **Settings → Environment Variables**, adicione:

| Nome | Valor |
|---|---|
| `DJANGO_SECRET_KEY` | uma chave longa e secreta (não use a do código) |
| `DJANGO_DEBUG` | `0` |

### 4. Criar as tabelas e copiar os dados
As tabelas são criadas a partir do seu computador, apontando para o banco da Vercel.

1. Na aba **Storage → (seu banco) → .env.local**, clique em **Show secret** e copie a linha
   `DATABASE_URL=...`.
2. Cole essa linha num arquivo novo `GestaoAcademia/.env` (ele **não** vai para o GitHub).
3. No terminal, dentro da pasta `GestaoAcademia`:

```bash
# 1) exporta os dados do SQLite local (sem sessões nem tabelas internas)
python manage.py dumpdata --natural-foreign --natural-primary \
  -e contenttypes -e auth.permission -e admin.logentry -e sessions \
  --indent 2 -o dados.local.json

# 2) aponta para o Postgres da Vercel, cria as tabelas e importa os dados
set -a; source .env; set +a          # (Git Bash / Linux / Mac)
python manage.py migrate
python manage.py loaddata dados.local.json
```

> Prefere começar só com os dados de exemplo? Troque o `loaddata` por
> `python manage.py popular` e depois `python manage.py createsuperuser`.

### 5. Publicar de novo
Em **Deployments**, abra o último deploy → **⋯ → Redeploy**. Pronto: o site fica em
`https://NOME-DO-PROJETO.vercel.app` e o ADM em `/admin/`.

A partir daí, todo `git push` na branch `main` publica sozinho.

## Problemas comuns

- **"404 NOT_FOUND" da Vercel (página branca em inglês)** → a Vercel não achou o Python.
  Em **Settings → Build and Deployment** confira: *Framework Preset* = **Other**,
  *Root Directory* **vazio** (raiz do repositório) e *Output Directory* desligado.
  Depois faça **Redeploy** do commit mais recente.

- **Erro 500 / "relation does not exist"** → faltou o passo 4 (`migrate`).
- **Erro 400 (Bad Request)** → usando um domínio próprio? Adicione-o em
  `DJANGO_ALLOWED_HOSTS` e `https://seu-dominio` em `DJANGO_CSRF_TRUSTED_ORIGINS`.
- **Página sem estilo** → confira se o deploy é do commit mais recente.
