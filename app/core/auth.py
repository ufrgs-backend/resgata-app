"""Dependências de autenticação/autorização usadas nas rotas.

OAuth2PasswordBearer aponta para /auth/login, o que faz o Swagger mostrar
o botão "Authorize" e enviar o header Authorization: Bearer <token> nas
chamadas feitas a partir da UI.
"""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decodificar_token
from app.models import Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

_CREDENCIAIS_INVALIDAS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Não foi possível validar as credenciais",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    try:
        payload = decodificar_token(token)
        usuario_id = payload.get("sub")
    except jwt.PyJWTError:
        raise _CREDENCIAIS_INVALIDAS

    if usuario_id is None:
        raise _CREDENCIAIS_INVALIDAS

    usuario = db.get(Usuario, int(usuario_id))
    if usuario is None:
        raise _CREDENCIAIS_INVALIDAS
    return usuario


def exigir_perfis(*perfis_permitidos: str):
    """Fábrica de dependência: só libera a rota para os tipo_perfil informados."""

    def verificador(usuario: Usuario = Depends(get_current_user)) -> Usuario:
        if usuario.tipo_perfil not in perfis_permitidos:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                f"Ação restrita a usuários do tipo: {', '.join(perfis_permitidos)}",
            )
        return usuario

    return verificador
