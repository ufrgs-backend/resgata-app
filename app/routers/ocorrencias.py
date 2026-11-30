"""Ocorrências (perdido/encontrado/resgate) - RESPONSÁVEL: Pessoa A
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/ocorrencias.py.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db

router = APIRouter(
    prefix="/ocorrencias",
    tags=["Ocorrências (perdido/encontrado/resgate)"],
    dependencies=[Depends(get_current_user)],
)

# TODO (Pessoa A):
#   POST   /ocorrencias             cadastrar pet perdido/encontrado/resgate  <-- ENTREGA ESSENCIAL
#   GET    /ocorrencias             filtros ?tipo=&status=&lat=&lng=&raio_km=  (mapa)
#   GET    /ocorrencias/{id}
#   PATCH  /ocorrencias/{id}/status regras de transição: pendente -> em_atendimento -> concluido
#   DELETE /ocorrencias/{id}        exclusão controlada (sugestão: marcar status 'cancelado')
#   Privacidade: no GET público arredondar lat/lng (ex.: 3 casas decimais ~100 m)


@router.get("")
def listar(db: Session = Depends(get_db)):
    # Substituir pela implementação real
    return []
