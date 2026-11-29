"""Anúncios de adoção"""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.auth import exigir_perfis, get_current_user
from app.core.database import get_db
from app.models import Animal, AnuncioAdocao, Usuario
from app.schemas.adocao import (
    AnuncioAdocaoCreate,
    AnuncioAdocaoDetalheOut,
    AnuncioAdocaoOut,
    AnuncioAdocaoStatusUpdate,
    AnuncioAdocaoUpdate,
)

router = APIRouter(
    prefix="/adocao",
    tags=["Anúncios de adoção"],
    dependencies=[Depends(get_current_user)],
)


@router.post("", response_model=AnuncioAdocaoOut, status_code=status.HTTP_201_CREATED)
def publicar_anuncio(
    dados: AnuncioAdocaoCreate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(exigir_perfis("ong")),
):
    if dados.responsavel_id != usuario_atual.id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "responsavel_id deve ser o do usuário autenticado"
        )
    responsavel = db.get(Usuario, dados.responsavel_id)
    if not responsavel:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Responsável não encontrado")
    if responsavel.tipo_perfil != "ong":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Responsável deve ser do tipo ong")

    anuncio = AnuncioAdocao(**dados.model_dump())
    db.add(anuncio)
    db.commit()
    db.refresh(anuncio)
    return anuncio


@router.get("", response_model=list[AnuncioAdocaoOut])
def listar(
    status_anuncio: str | None = None,
    especie: str | None = None,
    porte: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    consulta = select(AnuncioAdocao).order_by(AnuncioAdocao.id).offset(skip).limit(limit)
    if status_anuncio:
        consulta = consulta.where(AnuncioAdocao.status == status_anuncio)
    else:
        consulta = consulta.where(AnuncioAdocao.status != "cancelado")
    if especie or porte:
        consulta = consulta.join(AnuncioAdocao.animal)
        if especie:
            consulta = consulta.where(Animal.especie == especie)
        if porte:
            consulta = consulta.where(Animal.porte == porte)
    return db.scalars(consulta).all()


@router.get("/{anuncio_id}", response_model=AnuncioAdocaoDetalheOut)
def obter_anuncio(anuncio_id: int, db: Session = Depends(get_db)):
    anuncio = db.scalar(
        select(AnuncioAdocao)
        .where(AnuncioAdocao.id == anuncio_id)
        .options(selectinload(AnuncioAdocao.animal).selectinload(Animal.fotos))
    )
    if not anuncio:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    return anuncio


@router.patch("/{anuncio_id}", response_model=AnuncioAdocaoOut)
def atualizar_anuncio(anuncio_id: int, dados: AnuncioAdocaoUpdate, db: Session = Depends(get_db)):
    anuncio = db.get(AnuncioAdocao, anuncio_id)
    if not anuncio:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(anuncio, campo, valor)
    db.commit()
    db.refresh(anuncio)
    return anuncio


@router.patch("/{anuncio_id}/status", response_model=AnuncioAdocaoOut)
def atualizar_status(anuncio_id: int, dados: AnuncioAdocaoStatusUpdate, db: Session = Depends(get_db)):
    anuncio = db.get(AnuncioAdocao, anuncio_id)
    if not anuncio:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    if dados.status not in ("disponivel", "adotado", "cancelado"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Status deve ser 'disponivel', 'adotado' ou 'cancelado'")
    anuncio.status = dados.status
    db.commit()
    db.refresh(anuncio)
    return anuncio


@router.delete("/{anuncio_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_anuncio(anuncio_id: int, db: Session = Depends(get_db)):
    anuncio = db.get(AnuncioAdocao, anuncio_id)
    if not anuncio or anuncio.status == "cancelado":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    anuncio.status = "cancelado"
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
