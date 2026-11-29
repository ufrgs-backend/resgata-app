"""Login: troca e-mail + senha por um JWT (Bearer token)."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import criar_access_token, verificar_senha
from app.models import Usuario
from app.schemas.auth import TokenOut

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """OAuth2PasswordRequestForm usa os campos `username` e `password`.
    Aqui `username` é o e-mail cadastrado em /usuarios.
    """
    usuario = db.scalar(select(Usuario).where(Usuario.email == form.username))
    if not usuario or not verificar_senha(form.password, usuario.senha_hash):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = criar_access_token(
        {"sub": str(usuario.id), "tipo_perfil": usuario.tipo_perfil}
    )
    return TokenOut(access_token=access_token)
