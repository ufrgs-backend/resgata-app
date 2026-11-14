"""Hash de senha usando só a biblioteca padrão (PBKDF2-SHA256).
Formato salvo em usuarios.senha_hash: pbkdf2_sha256$iteracoes$salt_hex$hash_hex
"""
import hashlib
import hmac
import secrets

_ITERACOES = 390_000


def gerar_hash_senha(senha: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, _ITERACOES)
    return f"pbkdf2_sha256${_ITERACOES}${salt.hex()}${dk.hex()}"


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        _, iteracoes, salt_hex, hash_hex = senha_hash.split("$")
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(salt_hex), int(iteracoes))
    return hmac.compare_digest(dk.hex(), hash_hex)
