"""Model: proteção de senhas e limite de tentativas da palavra secreta."""
import hashlib
import os
import secrets
import time

LIMITE_ERROS = 5          # erros seguidos na palavra secreta
JANELA_SEGUNDOS = 300     # depois disso a contagem recomeça

# Erros seguidos na palavra secreta, por e-mail (evita ficar chutando).
_ERROS = {}


def gerar_hash(senha):
    sal = os.urandom(16)
    resumo = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal, 600_000)
    return sal.hex() + ":" + resumo.hex()


def conferir_senha(senha, guardado):
    if not guardado:
        return False
    sal, resumo = guardado.split(":")
    novo = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(sal), 600_000)
    return secrets.compare_digest(novo.hex(), resumo)


def _erros_recentes(email):
    erros, quando = _ERROS.get(email, (0, 0))
    return 0 if time.time() - quando > JANELA_SEGUNDOS else erros


def tentativas_esgotadas(email):
    return _erros_recentes(email) >= LIMITE_ERROS


def registrar_erro(email):
    _ERROS[email] = (_erros_recentes(email) + 1, time.time())


def limpar_erros(email):
    _ERROS.pop(email, None)
