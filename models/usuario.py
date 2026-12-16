"""Model: usuários (consultas SQL e regras de validação)."""
import re
import sqlite3

from models.banco import conectar


# ---------- Validação ----------

def validar_cadastro(campo):
    """campo(chave) devolve o texto digitado, sem espaços nas pontas.
    Devolve (mensagem_de_erro, None) ou (None, dados_limpos)."""
    nome, email = campo("name").replace("@", "").strip(), campo("email").lower()
    if len(nome) > 12:
        return "O nome de usuário pode ter até 12 caracteres", None
    telefone, senha = campo("phone"), campo("password")

    if not nome or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Preencha o nome de usuário e um e-mail válido", None
    if not 8 <= len(re.sub(r"\D", "", telefone)) <= 15:
        return "O telefone deve ter de 8 a 15 dígitos", None
    if len(senha) < 8 or senha != campo("passconfirmation"):
        return "As senhas devem ser iguais e ter 8 caracteres ou mais", None
    palavra = campo("secret").casefold()
    if not 1 <= len(palavra) <= 10:
        return "A palavra secreta deve ter até 10 caracteres", None
    if not campo("agreement"):
        return "É preciso aceitar as condições", None
    return None, {"nome": nome, "email": email, "telefone": telefone,
                  "senha": senha, "palavra": palavra}


def limpar_nome_usuario(valor):
    """Devolve o nome sem '@' (1 a 12 letras) ou None se for inválido."""
    nome = str(valor).replace("@", "").strip()
    return nome if 1 <= len(nome) <= 12 else None


def limpar_nova_senha(valor):
    """Devolve a nova senha (mínimo 8 caracteres) ou None se for curta."""
    nova = str(valor).strip()
    return nova if len(nova) >= 8 else None


# ---------- Consultas ----------

def normalizar_telefone(telefone):
    """Deixa só os números e ignora o código do Brasil (55)."""
    digitos = "".join(c for c in telefone if c.isdigit())
    if len(digitos) > 11 and digitos.startswith("55"):
        digitos = digitos[2:]
    return digitos


def impedir_telefone_repetido(conexao, telefone, ignorar_id=0):
    conexao.create_function("so_numeros", 1, normalizar_telefone)
    # Trava a escrita para dois cadastros simultâneos não passarem juntos.
    conexao.execute("BEGIN IMMEDIATE")
    repetido = conexao.execute(
        "SELECT 1 FROM usuarios WHERE so_numeros(telefone) = ? AND id <> ?",
        (normalizar_telefone(telefone), ignorar_id),
    ).fetchone()
    if repetido:
        raise sqlite3.IntegrityError("telefone já cadastrado")


def cadastrar_usuario(nome, email, telefone, sobrenome=None, senha_hash=None, palavra_hash=None):
    with conectar() as conexao:
        impedir_telefone_repetido(conexao, telefone)
        # Contas do site não podem repetir o nome de usuário de ninguém.
        if senha_hash and nome_em_uso(conexao, nome):
            raise sqlite3.IntegrityError("nome de usuário já cadastrado")
        cursor = conexao.execute("""
            INSERT INTO usuarios (id, nome, email, telefone, sobrenome, senha_hash, palavra_hash)
            VALUES (
                -- usa o menor número que estiver livre
                (SELECT CASE
                    WHEN NOT EXISTS (SELECT 1 FROM usuarios WHERE id = 1) THEN 1
                    ELSE (SELECT MIN(u.id) + 1 FROM usuarios u
                          WHERE NOT EXISTS (SELECT 1 FROM usuarios WHERE id = u.id + 1))
                END),
                ?, ?, ?, ?, ?, ?)
        """, (nome, email, telefone, sobrenome, senha_hash, palavra_hash))

        return cursor.lastrowid


def listar_usuarios():
    with conectar() as conexao:
        return conexao.execute("""
            SELECT id, nome, email, telefone, data_cadastro
            FROM usuarios
            ORDER BY id
        """).fetchall()


def buscar_por_id(usuario_id):
    with conectar() as conexao:
        return conexao.execute("""
            SELECT * FROM usuarios WHERE id = ?
        """, (usuario_id,)).fetchone()


def buscar_por_nome(nome):
    with conectar() as conexao:
        return conexao.execute("""
            SELECT * FROM usuarios
            WHERE nome LIKE ? COLLATE NOCASE
            ORDER BY nome
        """, (f"%{nome}%",)).fetchall()


def atualizar_usuario(usuario_id, nome, email, telefone):
    with conectar() as conexao:
        impedir_telefone_repetido(conexao, telefone, usuario_id)
        cursor = conexao.execute("""
            UPDATE usuarios
            SET nome = ?, email = ?, telefone = ?
            WHERE id = ?
        """, (nome, email, telefone, usuario_id))

        return cursor.rowcount > 0


def excluir_usuario(usuario_id):
    with conectar() as conexao:
        cursor = conexao.execute("""
            DELETE FROM usuarios WHERE id = ?
        """, (usuario_id,))

        return cursor.rowcount > 0


def buscar_login(email):
    with conectar() as conexao:
        return conexao.execute(
            "SELECT id, senha_hash, palavra_hash FROM usuarios WHERE lower(email) = ?", (email,)).fetchone()


def buscar_senha(usuario_id):
    with conectar() as conexao:
        linha = conexao.execute(
            "SELECT senha_hash FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return linha["senha_hash"] if linha else None


def trocar_senha(usuario_id, senha_hash):
    with conectar() as conexao:
        conexao.execute(
            "UPDATE usuarios SET senha_hash = ? WHERE id = ?", (senha_hash, usuario_id))


def nome_em_uso(conexao, nome, ignorar_id=0):
    conexao.create_function("minusculo", 1, str.casefold)
    return conexao.execute(
        "SELECT 1 FROM usuarios WHERE minusculo(nome) = ? AND id <> ?", (nome.casefold(), ignorar_id)).fetchone() is not None


def conferir_repetidos(email, telefone, nome):
    """Diz quais dos dados já pertencem a alguma conta."""
    with conectar() as conexao:
        conexao.create_function("so_numeros", 1, normalizar_telefone)
        return {
            "email": bool(email) and conexao.execute(
                "SELECT 1 FROM usuarios WHERE lower(email) = ?", (email.lower(),)).fetchone() is not None,
            "telefone": bool(telefone) and conexao.execute(
                "SELECT 1 FROM usuarios WHERE so_numeros(telefone) = ?",
                (normalizar_telefone(telefone),)).fetchone() is not None,
            "usuario": bool(nome) and nome_em_uso(conexao, nome),
        }


def buscar_perfil(usuario_id):
    with conectar() as conexao:
        linha = conexao.execute(
            "SELECT nome, email, telefone, COALESCE(date(data_cadastro), substr(data_cadastro, 1, 10)) AS desde, "
            "usuario_trocado FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return dict(linha) if linha else None


def trocar_nome_uma_vez(usuario_id, nome):
    """Devolve "ok", "ja_trocou", "igual" ou "repetido"."""
    with conectar() as conexao:
        conexao.execute("BEGIN IMMEDIATE")
        conta = conexao.execute(
            "SELECT nome, usuario_trocado FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        if not conta or conta["usuario_trocado"]:
            return "ja_trocou"
        if conta["nome"] == nome:
            return "igual"
        if nome_em_uso(conexao, nome, usuario_id):
            return "repetido"
        conexao.execute(
            "UPDATE usuarios SET nome = ?, usuario_trocado = 1 WHERE id = ?", (nome, usuario_id))
        return "ok"
