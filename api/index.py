"""
Ponto de entrada na Vercel.

A Vercel transforma todo arquivo .py da pasta api/ numa função. Este arquivo
carrega o Django (que fica em GestaoAcademia/) e o vercel.json manda todas as
URLs do site para cá.
"""
import os
import sys
from pathlib import Path

PASTA_DJANGO = Path(__file__).resolve().parent.parent / "GestaoAcademia"
sys.path.insert(0, str(PASTA_DJANGO))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "GestaoAcademia.settings")

from django.core.wsgi import get_wsgi_application  # noqa: E402

app = get_wsgi_application()
