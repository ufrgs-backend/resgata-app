"""Campanhas de doação - RESPONSÁVEL: Pessoa B
Siga o padrão de app/routers/usuarios.py. Crie o schema em app/schemas/campanhas.py.
"""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.campanha import CampanhaDoacao, ItemCampanha
from app.schemas.campanhas import (
    CampanhaCreate,
    CampanhaOut,
    CampanhaUpdate,
    ItemCampanhaCreate,
    ItemCampanhaOut,
    ItemCampanhaUpdate,
)

router = APIRouter(
    prefix="/campanhas",
    tags=["Campanhas de doação"],
    dependencies=[Depends(get_current_user)],
)


@router.post("", response_model=CampanhaOut, status_code=status.HTTP_201_CREATED)
def criar_campanha(dados: CampanhaCreate, db: Session = Depends(get_db)):
    itens_data = dados.itens
    campanha = CampanhaDoacao(**dados.model_dump(exclude={"itens"}))
    for item in itens_data:
        campanha.itens.append(ItemCampanha(**item.model_dump()))
    db.add(campanha)
    db.commit()
    db.refresh(campanha)
    return campanha


@router.get("", response_model=list[CampanhaOut])
def listar_campanhas(
    status: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    consulta = select(CampanhaDoacao).order_by(CampanhaDoacao.id).offset(skip).limit(limit)
    if status:
        consulta = consulta.where(CampanhaDoacao.status == status)
    return db.scalars(consulta).all()


@router.get("/{campanha_id}", response_model=CampanhaOut)
def obter_campanha(campanha_id: int, db: Session = Depends(get_db)):
    campanha = db.get(CampanhaDoacao, campanha_id)
    if not campanha:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Campanha não encontrada")
    return campanha


@router.patch("/{campanha_id}", response_model=CampanhaOut)
def atualizar_campanha(campanha_id: int, dados: CampanhaUpdate, db: Session = Depends(get_db)):
    campanha = db.get(CampanhaDoacao, campanha_id)
    if not campanha:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Campanha não encontrada")
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(campanha, campo, valor)
    db.commit()
    db.refresh(campanha)
    return campanha


@router.delete("/{campanha_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_campanha(campanha_id: int, db: Session = Depends(get_db)):
    campanha = db.get(CampanhaDoacao, campanha_id)
    if not campanha:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Campanha não encontrada")
    db.delete(campanha)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{campanha_id}/itens", response_model=ItemCampanhaOut, status_code=status.HTTP_201_CREATED)
def adicionar_item(campanha_id: int, dados: ItemCampanhaCreate, db: Session = Depends(get_db)):
    campanha = db.get(CampanhaDoacao, campanha_id)
    if not campanha:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Campanha não encontrada")
    item = ItemCampanha(campanha_id=campanha_id, **dados.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{campanha_id}/itens/{item_id}", response_model=ItemCampanhaOut)
def atualizar_item(campanha_id: int, item_id: int, dados: ItemCampanhaUpdate, db: Session = Depends(get_db)):
    item = db.scalar(
        select(ItemCampanha).where(ItemCampanha.id == item_id, ItemCampanha.campanha_id == campanha_id)
    )
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item não encontrado")
    item.status_item = dados.status_item
    db.commit()
    db.refresh(item)
    return item
