"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os
import sys
from pathlib import Path

# Na Vercel o código roda a partir da raiz do repositório: coloca a pasta
# GestaoAcademia/ (onde ficam manage.py e o app) no caminho de importação.
PASTA_PROJETO = str(Path(__file__).resolve().parent.parent)
if PASTA_PROJETO not in sys.path:
    sys.path.insert(0, PASTA_PROJETO)

from django.core.wsgi import get_wsgi_application  # noqa: E402

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "GestaoAcademia.settings")

application = get_wsgi_application()
app = application  # nome que a Vercel procura
