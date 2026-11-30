"""Tarefas de cuidado - RESPONSÁVEL: Pessoa A
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/tarefas.py.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db

router = APIRouter(
    prefix="/tarefas",
    tags=["Tarefas de cuidado"],
    dependencies=[Depends(get_current_user)],
)

# TODO (Pessoa A):
#   POST   /tarefas                 vincular a ocorrencia_id e/ou animal_id (pelo menos um)
#   GET    /tarefas                 filtros ?status=&prioridade=&responsavel_id=&atrasadas=true
#   PATCH  /tarefas/{id}
#   DELETE /tarefas/{id}


@router.get("")
def listar(db: Session = Depends(get_db)):
    # Substituir pela implementação real
    return []
