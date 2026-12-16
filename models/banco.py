"""Model: conexão com o SQLite e criação das tabelas."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

# O banco fica na pasta banco_de_dados, na raiz do projeto.
DB_PATH = Path(__file__).resolve().parent.parent / "banco_de_dados" / "usuarios.db"


@contextmanager
def conectar():
    """Abre a conexão e garante seu fechamento."""
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row

    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def criar_tabela():
    """Cria a tabela se ela ainda não existir."""
    with conectar() as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                telefone TEXT NOT NULL,
                data_cadastro TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS historias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                texto TEXT NOT NULL
            )
        """)

        if "usuario_id" not in [c["name"] for c in conexao.execute("PRAGMA table_info(historias)")]:
            conexao.execute("ALTER TABLE historias ADD COLUMN usuario_id INTEGER")

        existentes = [c["name"] for c in conexao.execute("PRAGMA table_info(historias)")]
        for coluna, tipo in (("cor", "TEXT DEFAULT ''"), ("criada", "TEXT DEFAULT ''"),
                             ("fixada", "INTEGER DEFAULT 0"), ("publica", "INTEGER DEFAULT 0")):
            if coluna not in existentes:
                conexao.execute(f"ALTER TABLE historias ADD COLUMN {coluna} {tipo}")

        # Como o id é reaproveitado, as histórias têm que sair junto com o dono.
        # Os gatilhos valem também para o que for apagado pelo DB Browser.
        conexao.execute("""
            CREATE TRIGGER IF NOT EXISTS apagar_historias_do_usuario
            AFTER DELETE ON usuarios
            BEGIN DELETE FROM historias WHERE usuario_id = OLD.id; END
        """)
        conexao.execute("""
            CREATE TRIGGER IF NOT EXISTS limpar_historias_antigas
            AFTER INSERT ON usuarios
            BEGIN DELETE FROM historias WHERE usuario_id = NEW.id; END
        """)

        # Acrescenta as colunas usadas pelo site, sem apagar os registros.
        colunas = [c["name"] for c in conexao.execute("PRAGMA table_info(usuarios)")]
        if "usuario_trocado" not in colunas:
            conexao.execute("ALTER TABLE usuarios ADD COLUMN usuario_trocado INTEGER DEFAULT 0")
        for coluna in ("sobrenome", "senha_hash", "palavra_hash"):
            if coluna not in colunas:
                conexao.execute(f"ALTER TABLE usuarios ADD COLUMN {coluna} TEXT")

        # O SQLite grava a hora em UTC (3 horas a mais no Brasil). Este gatilho
        # troca pela hora do computador, mesmo para contas criadas no DB Browser.
        conexao.execute("""
            CREATE TRIGGER IF NOT EXISTS horario_local_do_cadastro
            AFTER INSERT ON usuarios
            BEGIN
                UPDATE usuarios SET data_cadastro = datetime('now', 'localtime') WHERE id = NEW.id;
            END
        """)

        # Corrige uma única vez as contas antigas, que ficaram em UTC.
        if conexao.execute("PRAGMA user_version").fetchone()[0] < 1:
            conexao.execute(
                "UPDATE usuarios SET data_cadastro = "
                "COALESCE(datetime(data_cadastro, 'localtime'), data_cadastro)")
            conexao.execute("PRAGMA user_version = 1")
