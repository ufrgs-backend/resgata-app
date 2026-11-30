"""Rotas completas de animais e gestão de fotos."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models import Animal, FotoAnimal, Usuario
from app.schemas.animais import (
    AnimalCreate,
    AnimalOut,
    AnimalUpdate,
    FotoCreate,
    FotoOut,
    FotoUpdate,
)

router = APIRouter(
    prefix="/animais",
    tags=["Animais"],
    dependencies=[Depends(get_current_user)],
)


# --- ROTAS PRINCIPAIS DE ANIMAIS ---
@router.post("", response_model=AnimalOut, status_code=status.HTTP_201_CREATED)
def criar_animal(
    dados: AnimalCreate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Cadastra um animal e salva suas fotos no mesmo envio."""
    # O responsável pelo animal é sempre quem está autenticado, nunca um id arbitrário do corpo
    if dados.usuario_id != usuario_atual.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="usuario_id deve ser o do usuário autenticado",
        )

    # Separa as fotos dos dados do animal
    dados_dict = dados.model_dump(exclude={"fotos"})
    animal = Animal(**dados_dict)

    # Cria os registros de FotoAnimal vinculados
    for url in dados.fotos:
        animal.fotos.append(FotoAnimal(foto_url=url))

    db.add(animal)
    db.commit()
    db.refresh(animal)
    return animal


@router.get("", response_model=list[AnimalOut])
def listar_animais(
    especie: str | None = None,
    porte: str | None = None,
    genero: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Lista animais com paginação e filtros opcionais."""
    consulta = (
        select(Animal)
        .options(selectinload(Animal.fotos))
        .order_by(Animal.id)
        .offset(skip)
        .limit(limit)
    )

    if especie:
        consulta = consulta.where(Animal.especie == especie)
    if porte:
        consulta = consulta.where(Animal.porte == porte)
    if genero:
        consulta = consulta.where(Animal.genero == genero)

    return db.scalars(consulta).all()


@router.get("/{animal_id}", response_model=AnimalOut)
def obter_animal(animal_id: int, db: Session = Depends(get_db)):
    """Retorna os detalhes de um animal específico por ID."""
    animal = db.get(Animal, animal_id, options=[selectinload(Animal.fotos)])
    if not animal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Animal não encontrado",
        )
    return animal


@router.patch("/{animal_id}", response_model=AnimalOut)
def atualizar_animal(
    animal_id: int,
    dados: AnimalUpdate,
    db: Session = Depends(get_db),
):
    """Atualiza campos do animal e, opcionalmente, substitui a galeria de fotos."""
    animal = db.get(Animal, animal_id)
    if not animal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Animal não encontrado",
        )

    dados_dict = dados.model_dump(exclude_unset=True)

    # Se a chave 'fotos' foi enviada, substitui todas as fotos atuais
    if "fotos" in dados_dict:
        novas_urls = dados_dict.pop("fotos")
        if novas_urls is not None:
            animal.fotos = [FotoAnimal(foto_url=url) for url in novas_urls]

    # Atualiza os demais campos informados
    for campo, valor in dados_dict.items():
        setattr(animal, campo, valor)

    db.commit()
    db.refresh(animal)
    return animal


# --- ROTAS DE GESTÃO DE FOTOS ---


@router.post(
    "/{animal_id}/fotos",
    response_model=FotoOut,
    status_code=status.HTTP_201_CREATED,
)
def adicionar_foto(
    animal_id: int,
    dados: FotoCreate,
    db: Session = Depends(get_db),
):
    """Adiciona uma nova foto avulsa a um animal existente."""
    animal = db.get(Animal, animal_id)
    if not animal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Animal não encontrado",
        )
    # TRAVA: máximo de 10 fotos
    if len(animal.fotos) >= 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limite atingido: um animal pode ter no máximo 10 fotos cadastradas.",
        )

    nova_foto = FotoAnimal(animal_id=animal_id, foto_url=dados.foto_url)
    db.add(nova_foto)
    db.commit()
    db.refresh(nova_foto)
    return nova_foto


@router.patch("/{animal_id}/fotos/{foto_id}", response_model=FotoOut)
def substituir_foto(
    animal_id: int,
    foto_id: int,
    dados: FotoUpdate,
    db: Session = Depends(get_db),
):
    """Substitui a URL de uma foto específica."""
    foto = db.get(FotoAnimal, foto_id)
    if not foto or foto.animal_id != animal_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foto não encontrada para este animal",
        )

    foto.foto_url = dados.foto_url
    db.commit()
    db.refresh(foto)
    return foto


@router.delete(
    "/{animal_id}/fotos/{foto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remover_foto(
    animal_id: int,
    foto_id: int,
    db: Session = Depends(get_db),
):
    """Exclui uma foto específica do animal."""
    foto = db.get(FotoAnimal, foto_id)
    if not foto or foto.animal_id != animal_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foto não encontrada para este animal",
        )

    # TRAVA: o animal precisa manter pelo menos 1 foto ativa
    animal = db.get(Animal, animal_id)
    if animal and len(animal.fotos) <= 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível excluir a única foto do animal. Adicione outra foto antes de remover esta.",
        )

    db.delete(foto)
    db.commit()
    return None
