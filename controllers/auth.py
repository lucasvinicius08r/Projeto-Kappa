"""Controller: cadastro, login, logout e dados da conta."""
import sqlite3

from flask import Blueprint, g, request

from controllers.respostas import aviso, json_resposta, ler_json
from controllers.sessao import abrir_sessao, api_protegida, encerrar_sessao
from models import seguranca
from models import usuario as usuario_model

bp = Blueprint("auth", __name__)


def _formulario():
    """Devolve campo(chave), que lê um campo do formulário sem espaços nas pontas."""
    return lambda chave: request.form.get(chave, "").strip()


@bp.post("/cadastrar")
def cadastrar():
    if (request.content_length or 0) > 10_000:
        return aviso(413, "Dados grandes demais")
    erro, novo = usuario_model.validar_cadastro(_formulario())
    if erro:
        return aviso(400, erro)
    try:
        usuario_id = usuario_model.cadastrar_usuario(
            novo["nome"], novo["email"], novo["telefone"], None,
            seguranca.gerar_hash(novo["senha"]), seguranca.gerar_hash(novo["palavra"]))
    except sqlite3.IntegrityError:
        return aviso(409, "Não foi possível registrar sua conta")
    return abrir_sessao(usuario_id)


@bp.post("/entrar")
def entrar():
    if (request.content_length or 0) > 10_000:
        return aviso(413, "Dados grandes demais")
    campo = _formulario()
    conta = usuario_model.buscar_login(campo("email").lower())
    if not conta or not seguranca.conferir_senha(campo("password"), conta["senha_hash"]):
        return aviso(401, "E-mail ou senha incorretos")
    return abrir_sessao(conta["id"])


@bp.post("/api/sair")
def sair():
    encerrar_sessao()
    return json_resposta({})


@bp.post("/api/conferir")
def conferir():
    dados, erro = ler_json()
    if erro:
        return erro
    return json_resposta(usuario_model.conferir_repetidos(
        *(str(dados.get(c, "")).strip() for c in ("email", "telefone", "usuario"))))


@bp.post("/api/senha")
def alterar_senha():
    dados, erro = ler_json()
    if erro:
        return erro
    email = str(dados.get("email", "")).strip().lower()
    if seguranca.tentativas_esgotadas(email):
        return json_resposta({}, 429)
    conta = usuario_model.buscar_login(email)
    palavra = str(dados.get("palavra", "")).strip().casefold()
    if not conta or not seguranca.conferir_senha(palavra, conta["palavra_hash"]):
        seguranca.registrar_erro(email)
        return json_resposta({}, 403)
    seguranca.limpar_erros(email)
    nova = usuario_model.limpar_nova_senha(dados.get("nova", ""))
    if nova is None:
        return json_resposta({}, 400)
    usuario_model.trocar_senha(conta["id"], seguranca.gerar_hash(nova))
    return json_resposta({})


@bp.post("/api/usuario")
@api_protegida
def trocar_usuario():
    dados, erro = ler_json()
    if erro:
        return erro
    nome = usuario_model.limpar_nome_usuario(dados.get("nome", ""))
    if nome is None:
        return json_resposta({}, 400)
    resultado = usuario_model.trocar_nome_uma_vez(g.usuario_id, nome)
    return json_resposta({"resultado": resultado}, 200 if resultado == "ok" else 409)


@bp.get("/api/perfil")
@api_protegida
def perfil():
    return json_resposta(usuario_model.buscar_perfil(g.usuario_id))
