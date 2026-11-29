"""Hash de senha usando só a biblioteca padrão (PBKDF2-SHA256).
Formato salvo em usuarios.senha_hash: pbkdf2_sha256$iteracoes$salt_hex$hash_hex
"""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings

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


def criar_access_token(dados: dict, expira_em: timedelta | None = None) -> str:
    """Gera um JWT assinado. `dados` deve conter ao menos `sub` (id do usuário)."""
    para_codificar = dados.copy()
    expira = datetime.now(timezone.utc) + (
        expira_em or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    para_codificar["exp"] = expira
    return jwt.encode(para_codificar, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decodificar_token(token: str) -> dict:
    """Decodifica e valida o JWT. Levanta jwt.PyJWTError se inválido/expirado."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
