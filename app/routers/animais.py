"""Animais - RESPONSÁVEL: Pessoa A
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/animais.py.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(prefix="/animais", tags=["Animais"])

# TODO (Pessoa A):
#   POST   /animais                 cadastrar animal (+ lista de foto_url -> fotos_animais)
#   GET    /animais                 listar com filtros ?especie=&porte=&genero=
#   GET    /animais/{id}            detalhe com fotos
#   PATCH  /animais/{id}            editar (só quem cadastrou)
#   POST   /animais/{id}/fotos      adicionar foto
#   DELETE /animais/{id}/fotos/{foto_id}


@router.get("")
def listar(db: Session = Depends(get_db)):
    # Substituir pela implementação real
    return []
