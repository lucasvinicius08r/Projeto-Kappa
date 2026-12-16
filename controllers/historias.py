"""Controller: mural, editor e API das histórias."""
from flask import Blueprint, g, render_template

from controllers.respostas import json_resposta, ler_json
from controllers.sessao import api_protegida, pagina_protegida
from models import historia as historia_model
from models import usuario as usuario_model

bp = Blueprint("historias", __name__)


# ---------- Páginas ----------

@bp.get("/mural.html")
@pagina_protegida
def mural():
    # O controller busca os dados no model e entrega para a view.
    perfil = usuario_model.buscar_perfil(g.usuario_id)
    perfil["desde"] = "/".join(reversed((perfil["desde"] or "").split("-")))  # dia/mês/ano
    return render_template("mural.html", historias=historia_model.listar_historias(g.usuario_id),
                           perfil=perfil)


@bp.get("/historias.html")
@pagina_protegida
def escrever():
    return render_template("escrever.html")


# ---------- API (JSON) ----------

def _salvar(historia_id=None):
    dados, erro = ler_json()
    if erro:
        return erro
    historia = historia_model.limpar_historia(dados)
    if historia is None:
        return json_resposta({}, 400)
    titulo, texto, cor = historia
    if historia_id is None:
        historia_id = historia_model.criar_historia(g.usuario_id, titulo, texto, cor)
    elif not historia_model.editar_historia(g.usuario_id, historia_id, titulo, texto, cor):
        return json_resposta({}, 404)
    return json_resposta({"id": historia_id})


@bp.get("/api/historias")
@api_protegida
def listar():
    return json_resposta(historia_model.listar_historias(g.usuario_id))


@bp.post("/api/historias")
@api_protegida
def criar():
    return _salvar()


@bp.put("/api/historias/<int:historia_id>")
@api_protegida
def editar(historia_id):
    return _salvar(historia_id)


@bp.put("/api/historias/<int:historia_id>/marca")
@api_protegida
def marcar(historia_id):
    dados, erro = ler_json()
    if erro:
        return erro
    marca = str(dados.get("marca"))
    if not historia_model.marcar_historia(g.usuario_id, historia_id, marca, bool(dados.get("valor"))):
        return json_resposta({}, 404)
    return json_resposta({})


@bp.delete("/api/historias/<int:historia_id>")
@api_protegida
def apagar(historia_id):
    if not historia_model.apagar_historia(g.usuario_id, historia_id):
        return json_resposta({}, 404)
    return json_resposta({})
