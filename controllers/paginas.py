"""Controller: páginas que não dependem de login."""
from flask import Blueprint, render_template

bp = Blueprint("paginas", __name__)


@bp.get("/")
def inicio():
    return render_template("inicio.html")


@bp.get("/Kappa.tela principal.html")
def inicio_antigo():
    return render_template("inicio.html")


@bp.get("/condicoes.html")
def condicoes():
    return render_template("condicoes.html")


@bp.get("/Kappa.html")
def cadastro():
    return render_template("cadastro.html")


@bp.get("/login.html")
def login():
    return render_template("login.html")
