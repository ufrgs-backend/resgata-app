"""Disponibilidade de voluntários - RESPONSÁVEL: Pessoa B
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/voluntarios.py.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.core.security import gerar_hash_senha
from app.models import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioOut, UsuarioUpdate

router = APIRouter(prefix="/voluntarios", tags=["Disponibilidade de voluntários"])


@router.post("", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def criar_usuario(dados: UsuarioCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Usuario).where(Usuario.email == dados.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "E-mail já cadastrado")

    usuario = Usuario(
        **dados.model_dump(exclude={"senha"}),
        senha_hash=gerar_hash_senha(dados.senha),
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


# TODO (Pessoa B):
#   POST   /voluntarios             cadastrar disponibilidade (usuario tipo voluntario)
#   GET    /voluntarios             filtros ?tipo_ajuda=&regiao=&status=
#   PATCH  /voluntarios/{id}        mudar status_disponibilidade
#   DELETE /voluntarios/{id}


@router.get("")
def listar(db: Session = Depends(get_db)):
    # Substituir pela implementação real
    return []
