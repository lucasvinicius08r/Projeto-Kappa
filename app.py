"""Kappa: bloco de notas digital para escrever e guardar histórias.

Aplicação Flask com modelo MVC:
  models/       dados e regras (SQLite, validações, senhas)
  views/        páginas HTML (templates Jinja) e static/ (CSS, JS e imagens)
  controllers/  rotas: recebem o pedido, usam os models e escolhem a view

Para rodar:  python app.py
"""
from flask import Flask

from controllers import auth, historias, paginas
from controllers.respostas import aviso
from models.banco import criar_tabela


def criar_app():
    criar_tabela()
    app = Flask(__name__, template_folder="views", static_folder="static")
    for modulo in (paginas, auth, historias):
        app.register_blueprint(modulo.bp)

    @app.errorhandler(404)
    @app.errorhandler(405)
    def nao_encontrada(_erro):
        return aviso(404, "Página não encontrada")

    return app


app = criar_app()

if __name__ == "__main__":
    print("Abra http://localhost:8000 no navegador (Ctrl+C para parar)")
    app.run(host="127.0.0.1", port=8000, threaded=True)
