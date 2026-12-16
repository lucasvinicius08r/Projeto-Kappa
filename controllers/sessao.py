"""Controller: sessão de login (cookie) e proteção das rotas."""
import secrets
from functools import wraps

from flask import g, redirect, request

from controllers.respostas import json_resposta
from models import usuario as usuario_model

# Quem está logado (some quando o servidor é desligado).
SESSOES = {}


def usuario_atual():
    """Devolve o id de quem está logado ou None."""
    sessao = SESSOES.get(request.cookies.get("sessao"))
    # Se a conta foi apagada, outra pode ter ficado com o mesmo id.
    if sessao and usuario_model.buscar_senha(sessao[0]) == sessao[1]:
        return sessao[0]
    return None


def abrir_sessao(usuario_id):
    """Cria a sessão e manda a pessoa para o mural."""
    token = secrets.token_urlsafe(32)
    SESSOES[token] = (usuario_id, usuario_model.buscar_senha(usuario_id))
    resposta = redirect("/mural.html", code=303)
    resposta.set_cookie("sessao", token, httponly=True, samesite="Strict", path="/")
    return resposta


def encerrar_sessao():
    SESSOES.pop(request.cookies.get("sessao"), None)


def pagina_protegida(rota):
    """Páginas: quem não está logado volta para o login."""
    @wraps(rota)
    def protegida(*args, **kwargs):
        g.usuario_id = usuario_atual()
        if g.usuario_id is None:
            return redirect("/login.html", code=303)
        return rota(*args, **kwargs)
    return protegida


def api_protegida(rota):
    """API: quem não está logado recebe 401."""
    @wraps(rota)
    def protegida(*args, **kwargs):
        g.usuario_id = usuario_atual()
        if g.usuario_id is None:
            return json_resposta({}, 401)
        return rota(*args, **kwargs)
    return protegida
