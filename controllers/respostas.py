"""Controller: funções que montam as respostas (JSON, páginas de aviso)."""
import json

from flask import Response, render_template, request


def json_resposta(dados, status=200):
    return Response(json.dumps(dados), status=status, mimetype="application/json")


def aviso(status, mensagem):
    """Página de aviso (view erro.html) com o código HTTP indicado."""
    return render_template("erro.html", mensagem=mensagem), status


def ler_json():
    """Só aceita JSON. Devolve (dados, None) ou (None, resposta_de_erro)."""
    if request.headers.get("Content-Type") != "application/json":
        return None, json_resposta({}, 415)
    if (request.content_length or 0) > 50_000:
        return None, json_resposta({}, 413)
    try:
        dados = json.loads(request.get_data())
    except ValueError:
        dados = None
    if not isinstance(dados, dict):
        return None, json_resposta({}, 400)
    return dados, None
