
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import exigir_perfis, get_current_user
from app.core.database import get_db
from app.models import DisponibilidadeVoluntario, Usuario
from app.schemas.voluntarios import VoluntarioCreate, VoluntarioOut, VoluntarioUpdate

router = APIRouter(
    prefix="/voluntarios",
    tags=["Disponibilidade de voluntários"],
    dependencies=[Depends(get_current_user)],
)


@router.post("", response_model=VoluntarioOut, status_code=status.HTTP_201_CREATED)
def cadastrar_disponibilidade(
    dados: VoluntarioCreate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(exigir_perfis("voluntario")),
):
    if dados.usuario_id != usuario_atual.id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "usuario_id deve ser o do usuário autenticado"
        )
    usuario = db.get(Usuario, dados.usuario_id)
    if not usuario:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Usuário não encontrado")
    if usuario.tipo_perfil != "voluntario":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Usuário não é do tipo voluntário")

    disponibilidade = DisponibilidadeVoluntario(**dados.model_dump())
    db.add(disponibilidade)
    db.commit()
    db.refresh(disponibilidade)
    return disponibilidade


@router.get("", response_model=list[VoluntarioOut])
def listar_disponibilidades(
    tipo_ajuda: str | None = None,
    regiao: str | None = None,
    status_disponibilidade: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    consulta = (
        select(DisponibilidadeVoluntario)
        .order_by(DisponibilidadeVoluntario.id)
        .offset(skip)
        .limit(limit)
    )
    if tipo_ajuda:
        consulta = consulta.where(DisponibilidadeVoluntario.tipo_ajuda == tipo_ajuda)
    if regiao:
        consulta = consulta.where(DisponibilidadeVoluntario.regiao_atuacao == regiao)
    if status_disponibilidade:
        consulta = consulta.where(
            DisponibilidadeVoluntario.status_disponibilidade == status_disponibilidade
        )
    return db.scalars(consulta).all()


@router.get("/{voluntario_id}", response_model=VoluntarioOut)
def obter_disponibilidade(voluntario_id: int, db: Session = Depends(get_db)):
    disponibilidade = db.get(DisponibilidadeVoluntario, voluntario_id)
    if not disponibilidade:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Disponibilidade não encontrada")
    return disponibilidade


def _verificar_titularidade(disponibilidade: DisponibilidadeVoluntario, usuario_atual: Usuario) -> None:
    """Só o próprio voluntário (ou um usuário 'ong', como moderador) pode alterar a disponibilidade."""
    if disponibilidade.usuario_id != usuario_atual.id and usuario_atual.tipo_perfil != "ong":
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Apenas o próprio voluntário pode alterar esta disponibilidade",
        )


@router.patch("/{voluntario_id}", response_model=VoluntarioOut)
def atualizar_disponibilidade(
    voluntario_id: int,
    dados: VoluntarioUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    disponibilidade = db.get(DisponibilidadeVoluntario, voluntario_id)
    if not disponibilidade:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Disponibilidade não encontrada")
    _verificar_titularidade(disponibilidade, usuario_atual)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(disponibilidade, campo, valor)
    db.commit()
    db.refresh(disponibilidade)
    return disponibilidade


@router.delete("/{voluntario_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_disponibilidade(
    voluntario_id: int,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    disponibilidade = db.get(DisponibilidadeVoluntario, voluntario_id)
    if not disponibilidade:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Disponibilidade não encontrada")
    _verificar_titularidade(disponibilidade, usuario_atual)
    db.delete(disponibilidade)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
