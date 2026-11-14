"""Anúncios de adoção - RESPONSÁVEL: Pessoa B
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/adocao.py.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(prefix="/adocao", tags=["Anúncios de adoção"])

# TODO (Pessoa B):
#   POST   /adocao                  publicar anúncio (responsavel deve ser ong/protetor)  <-- ENTREGA ESSENCIAL
#   GET    /adocao                  listar ?status=disponivel&especie=&porte= (join com animais)
#   GET    /adocao/{id}             detalhe com dados do animal e fotos
#   PATCH  /adocao/{id}/status      disponivel -> adotado
#   DELETE /adocao/{id}


@router.get("")
def listar(db: Session = Depends(get_db)):
    # Substituir pela implementação real
    return []
