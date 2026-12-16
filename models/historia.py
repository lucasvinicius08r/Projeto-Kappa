"""Model: histórias (consultas SQL e regras de validação)."""
from models.banco import conectar

CORES = ("", "amarelo", "laranja", "turquesa", "verde", "rosa")


def limpar_historia(dados):
    """Devolve (titulo, texto, cor) ou None se a história estiver sem texto."""
    titulo = str(dados.get("titulo", "")).strip()[:500]
    texto = str(dados.get("texto", "")).strip()[:5000]
    cor = str(dados.get("cor", ""))
    if cor not in CORES:
        cor = ""
    if not texto:
        return None
    return titulo, texto, cor


# ---------- Consultas ----------

CAMPOS = "h.id, h.titulo, h.texto, h.cor, h.criada, h.fixada, h.publica"


def listar_historias(usuario_id):
    with conectar() as conexao:
        linhas = conexao.execute(
            f"SELECT {CAMPOS} FROM historias h WHERE usuario_id = ? "
            "ORDER BY fixada DESC, id DESC", (usuario_id,))
        return [dict(linha) for linha in linhas]


def listar_publicas():
    with conectar() as conexao:
        linhas = conexao.execute(
            f"SELECT {CAMPOS}, u.nome AS autor FROM historias h "
            "JOIN usuarios u ON u.id = h.usuario_id WHERE h.publica = 1 "
            "ORDER BY h.id DESC LIMIT 200")
        return [dict(linha) for linha in linhas]


def criar_historia(usuario_id, titulo, texto, cor):
    with conectar() as conexao:
        cursor = conexao.execute(
            "INSERT INTO historias (usuario_id, titulo, texto, cor, criada) "
            "VALUES (?, ?, ?, ?, date('now', 'localtime'))",
            (usuario_id, titulo, texto, cor))
        return cursor.lastrowid


def editar_historia(usuario_id, historia_id, titulo, texto, cor):
    with conectar() as conexao:
        cursor = conexao.execute(
            "UPDATE historias SET titulo = ?, texto = ?, cor = ? "
            "WHERE id = ? AND usuario_id = ?",
            (titulo, texto, cor, historia_id, usuario_id))
        return cursor.rowcount > 0


def marcar_historia(usuario_id, historia_id, marca, valor):
    if marca not in ("fixada", "publica"):
        return False
    with conectar() as conexao:
        cursor = conexao.execute(
            f"UPDATE historias SET {marca} = ? WHERE id = ? AND usuario_id = ?",
            (int(valor), historia_id, usuario_id))
        return cursor.rowcount > 0


def apagar_historia(usuario_id, historia_id):
    with conectar() as conexao:
        cursor = conexao.execute(
            "DELETE FROM historias WHERE id = ? AND usuario_id = ?",
            (historia_id, usuario_id))
        return cursor.rowcount > 0
