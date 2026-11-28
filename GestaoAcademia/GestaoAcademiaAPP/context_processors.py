from .chatbot import config as config_chatbot
from .registry import menu


def menu_lateral(request):
    rota = getattr(request, "resolver_match", None)
    slug_atual = rota.kwargs.get("slug") if rota else None
    return {"menu_grupos": menu(slug_atual)}


def chatbot(request):
    """Configuração do Iron (chatbot do canto inferior esquerdo)."""
    return {"iron_bot": config_chatbot(request)}
