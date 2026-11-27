# Publicar no PythonAnywhere

Passo a passo para colocar o sistema no ar de graça em https://www.pythonanywhere.com.
Nos comandos abaixo, troque `SEU_USUARIO` pelo seu usuário do PythonAnywhere.

## 1. Baixar o código

Crie uma conta gratuita, abra **Consoles → Bash** e rode:

```bash
git clone https://github.com/HDNW-CREATE/gest-o-de-academia.git
cd gest-o-de-academia
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd GestaoAcademia
python manage.py migrate
python manage.py collectstatic --noinput
```

## 2. Criar o site

1. Vá em **Web → Add a new web app → Manual configuration** e escolha a versão do Python
   igual à do ambiente virtual (`python3 --version`).
2. Em **Virtualenv**, informe: `/home/SEU_USUARIO/gest-o-de-academia/.venv`
3. Em **Static files**, adicione:
   - URL: `/static/`
   - Directory: `/home/SEU_USUARIO/gest-o-de-academia/GestaoAcademia/staticfiles`

## 3. Arquivo WSGI

Na aba **Web**, clique no link do arquivo WSGI, apague o conteúdo e cole:

```python
import os
import sys

path = "/home/SEU_USUARIO/gest-o-de-academia/GestaoAcademia"
if path not in sys.path:
    sys.path.insert(0, path)

os.environ["DJANGO_SETTINGS_MODULE"] = "GestaoAcademia.settings"
os.environ["DJANGO_SECRET_KEY"] = "troque-por-uma-chave-grande-e-aleatoria"
os.environ["DJANGO_DEBUG"] = "0"
os.environ["DJANGO_ALLOWED_HOSTS"] = "SEU_USUARIO.pythonanywhere.com"

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Para gerar uma chave secreta, rode no console:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

## 4. Ligar

Clique em **Reload** na aba **Web** e abra `https://SEU_USUARIO.pythonanywhere.com`.

## Atualizar depois de mudanças no GitHub

```bash
cd ~/gest-o-de-academia
git pull
source .venv/bin/activate
cd GestaoAcademia
python manage.py migrate
python manage.py collectstatic --noinput
```

Depois clique em **Reload** na aba **Web**.

> Atenção: o `git pull` traz o `db.sqlite3` do repositório. Se o site já tiver dados
> cadastrados direto no PythonAnywhere, faça uma cópia do `db.sqlite3` antes de atualizar.
