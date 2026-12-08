"""
Ponto de entrada na Vercel.

A Vercel transforma todo arquivo .py da pasta api/ numa função. Este arquivo
carrega o Django (que fica em GestaoAcademia/) e o vercel.json manda todas as
URLs do site para cá.

Detalhe: ao redirecionar, a Vercel entrega o caminho "/api/index" em vez do
endereço que a pessoa abriu. Por isso o vercel.json manda o caminho original
no parâmetro "__caminho", e o código abaixo o devolve ao Django.
"""
import os
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

PASTA_DJANGO = Path(__file__).resolve().parent.parent / "GestaoAcademia"
sys.path.insert(0, str(PASTA_DJANGO))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "GestaoAcademia.settings")

from django.core.wsgi import get_wsgi_application  # noqa: E402

django_app = get_wsgi_application()
PARAMETRO = "__caminho"


def preparar_banco():
    """
    Ao ligar o servidor: aplica as migrações e garante as contas de teste
    (usuario@gmail.com / 123 e admin@ironfit.com), seja no SQLite copiado para /tmp,
    seja num Postgres configurado em DATABASE_URL. Não apaga nem altera dados existentes.
    Para desligar, defina IRONFIT_PREPARAR_BANCO=0 na Vercel.
    """
    if os.environ.get("IRONFIT_PREPARAR_BANCO", "1") == "0":
        return
    from io import StringIO

    from django.core.management import call_command

    try:
        call_command("migrate", interactive=False, verbosity=0)
        call_command("popular", stdout=StringIO())
    except Exception as erro:  # o site continua no ar mesmo se isso falhar
        print(f"[IronFit] não foi possível preparar o banco: {erro!r}", file=sys.stderr)


preparar_banco()


def app(environ, start_response):
    query = environ.get("QUERY_STRING", "")
    if PARAMETRO in query:
        pares = parse_qsl(query, keep_blank_values=True)
        caminho = next((v for k, v in pares if k == PARAMETRO), None)
        if caminho is not None:
            if not caminho.startswith("/"):
                caminho = "/" + caminho
            environ["PATH_INFO"] = caminho
            environ["SCRIPT_NAME"] = ""
            environ["QUERY_STRING"] = urlencode([(k, v) for k, v in pares if k != PARAMETRO])
    return django_app(environ, start_response)
