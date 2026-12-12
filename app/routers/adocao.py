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
    if not anuncio or anuncio.status == "cancelado":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    return anuncio


TRANSOES_VALIDAS_ADOCAO: dict[str, list[str]] = {
    "disponivel": ["adotado", "cancelado"],
    "adotado": ["cancelado"],
    "cancelado": [],
}


def _verificar_titularidade(anuncio: AnuncioAdocao, usuario_atual: Usuario) -> None:
    """Só a ong responsável pelo anúncio (ou outra 'ong', como moderadora) pode alterá-lo."""
    if anuncio.responsavel_id != usuario_atual.id and usuario_atual.tipo_perfil != "ong":
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Apenas a ong responsável pode alterar este anúncio",
        )


@router.patch("/{anuncio_id}", response_model=AnuncioAdocaoOut)
def atualizar_anuncio(
    anuncio_id: int,
    dados: AnuncioAdocaoUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    anuncio = db.get(AnuncioAdocao, anuncio_id)
    if not anuncio:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    _verificar_titularidade(anuncio, usuario_atual)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(anuncio, campo, valor)
    db.commit()
    db.refresh(anuncio)
    return anuncio


@router.patch("/{anuncio_id}/status", response_model=AnuncioAdocaoOut)
def atualizar_status(
    anuncio_id: int,
    dados: AnuncioAdocaoStatusUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    anuncio = db.get(AnuncioAdocao, anuncio_id)
    if not anuncio:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    _verificar_titularidade(anuncio, usuario_atual)
    if dados.status not in ("disponivel", "adotado", "cancelado"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Status deve ser 'disponivel', 'adotado' ou 'cancelado'")
    status_atual = anuncio.status
    if dados.status != status_atual:
        permitidos = TRANSOES_VALIDAS_ADOCAO.get(status_atual, [])
        if dados.status not in permitidos:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Transição de status inválida: de '{status_atual}' para '{dados.status}'. Transições permitidas: {permitidos}.",
            )
    anuncio.status = dados.status
    db.commit()
    db.refresh(anuncio)
    return anuncio


@router.delete("/{anuncio_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_anuncio(
    anuncio_id: int,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    anuncio = db.get(AnuncioAdocao, anuncio_id)
    if not anuncio or anuncio.status == "cancelado":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Anúncio não encontrado")
    _verificar_titularidade(anuncio, usuario_atual)
    anuncio.status = "cancelado"
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
