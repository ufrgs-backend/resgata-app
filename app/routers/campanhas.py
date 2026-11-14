"""Campanhas de doação - RESPONSÁVEL: Pessoa B
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/campanhas.py.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(prefix="/campanhas", tags=["Campanhas de doação"])

# TODO (Pessoa B):
#   POST   /campanhas               criar campanha (+ itens)
#   GET    /campanhas               listar ?status=aberta
#   GET    /campanhas/{id}          detalhe com itens
#   PATCH  /campanhas/{id}          atualizar valor_arrecadado / status
#   POST   /campanhas/{id}/itens
#   PATCH  /campanhas/{id}/itens/{item_id}   em_falta -> atendido


@router.get("")
def listar(db: Session = Depends(get_db)):
    # Substituir pela implementação real
    return []
