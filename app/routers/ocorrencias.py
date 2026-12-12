"""Ocorrências (perdido/encontrado/resgate) - RESPONSÁVEL: Pessoa A
Compatível com a autenticação JWT do PR #14 e a suíte de testes do PR #15.
Rotas completas com proteção por token, validação de titularidade, integridade referencial,
filtros de mapa (Haversine), máquina de estados, dados aninhados (autor e animal com fotos)
e garantia de privacidade.
"""

import math
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.animal import Animal
from app.models.ocorrencia import Ocorrencia
from app.models.usuario import Usuario
from app.schemas.ocorrencias import (
    OcorrenciaCreate,
    OcorrenciaOut,
    OcorrenciaStatusUpdate,
    OcorrenciaUpdate,
)

# Proteção global do router por Bearer Token conforme adotado no PR #14 da Lúcia
router = APIRouter(
    prefix="/ocorrencias",
    tags=["Ocorrências (perdido/encontrado/resgate)"],
    dependencies=[Depends(get_current_user)],
)

# Máquina de estados: transições permitidas de status
TRANSOES_VALIDAS: dict[str, list[str]] = {
    "pendente": ["em_atendimento", "cancelado"],
    "em_atendimento": ["concluido", "cancelado"],
    "concluido": [],  # Estado final: não transiciona mais
    "cancelado": [],  # Estado final
}

# Opções de eager loading unificadas (autor + animal com fotos)
OPCOES_LOAD = [
    selectinload(Ocorrencia.usuario),
    selectinload(Ocorrencia.animal).selectinload(Animal.fotos),
]


def _arredondar_coordenadas(ocorrencia: Ocorrencia) -> Ocorrencia:
    """Regra de privacidade: arredonda latitude e longitude para 3 casas decimais (~100m)."""
    if ocorrencia.latitude is not None:
        ocorrencia.latitude = round(ocorrencia.latitude, 3)
    if ocorrencia.longitude is not None:
        ocorrencia.longitude = round(ocorrencia.longitude, 3)
    return ocorrencia


def _calcular_distancia_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Fórmula de Haversine para cálculo de distância em km na superfície da Terra."""
    raio_terra = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return raio_terra * c


@router.post("", response_model=OcorrenciaOut, status_code=status.HTTP_201_CREATED)
def criar_ocorrencia(
    dados: OcorrenciaCreate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Cadastra pet perdido/encontrado ou pedido de resgate (Entrega Essencial)."""
    # 1. Regra de segurança/autenticação: o autor DEVE ser o usuário autenticado no token
    if dados.usuario_id != usuario_atual.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="usuario_id deve ser o do usuário autenticado",
        )

    # 2. Validação de chave estrangeira: se informou animal_id, precisa existir no banco
    if dados.animal_id and not db.get(Animal, dados.animal_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Animal informado não encontrado",
        )

    dados_dict = dados.model_dump()
    if not dados_dict.get("data_ocorrencia"):
        dados_dict["data_ocorrencia"] = datetime.now(timezone.utc)

    ocorrencia = Ocorrencia(**dados_dict)
    db.add(ocorrencia)
    db.commit()
    db.refresh(ocorrencia)

    # Recarrega a ocorrência com autor e animal/fotos via eager loading
    ocorrencia_completa = db.scalar(
        select(Ocorrencia).where(Ocorrencia.id == ocorrencia.id).options(*OPCOES_LOAD)
    )
    return _arredondar_coordenadas(ocorrencia_completa or ocorrencia)


@router.get("", response_model=list[OcorrenciaOut])
def listar_ocorrencias(
    tipo: str | None = None,
    status_filtro: str | None = None,
    usuario_id: int | None = None,
    lat: float | None = None,
    lng: float | None = None,
    raio_km: float | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Lista ocorrências com filtros de tipo, status, meus casos (usuario_id) e mapa."""
    consulta = select(Ocorrencia).options(*OPCOES_LOAD).order_by(Ocorrencia.id.desc())

    # Filtro por tipo (perdido, encontrado, resgate)
    if tipo:
        consulta = consulta.where(Ocorrencia.tipo == tipo)

    # Filtro por status (se omitido, esconde ocorrências canceladas por padrão)
    if status_filtro:
        consulta = consulta.where(Ocorrencia.status == status_filtro)
    else:
        consulta = consulta.where(Ocorrencia.status != "cancelado")

    # Filtro por usuário específico (visão "Meus Casos")
    if usuario_id:
        consulta = consulta.where(Ocorrencia.usuario_id == usuario_id)

    # Se busca por raio no mapa for solicitada
    if lat is not None and lng is not None and raio_km is not None:
        delta_lat = raio_km / 111.0
        delta_lng = raio_km / (111.0 * math.cos(math.radians(lat)) or 1.0)
        consulta = consulta.where(
            Ocorrencia.latitude.is_not(None),
            Ocorrencia.longitude.is_not(None),
            Ocorrencia.latitude.between(lat - delta_lat, lat + delta_lat),
            Ocorrencia.longitude.between(lng - abs(delta_lng), lng + abs(delta_lng)),
        )
        candidatos = db.scalars(consulta).all()
        filtrados = [
            _arredondar_coordenadas(oc)
            for oc in candidatos
            if _calcular_distancia_km(lat, lng, oc.latitude, oc.longitude) <= raio_km
        ]
        return filtrados[skip : skip + limit]

    # Paginação padrão
    consulta = consulta.offset(skip).limit(limit)
    resultados = db.scalars(consulta).all()
    return [_arredondar_coordenadas(oc) for oc in resultados]


@router.get("/{ocorrencia_id}", response_model=OcorrenciaOut)
def obter_ocorrencia(ocorrencia_id: int, db: Session = Depends(get_db)):
    """Retorna detalhes de uma ocorrência específica com autor e animal/fotos."""
    ocorrencia = db.scalar(
        select(Ocorrencia).where(Ocorrencia.id == ocorrencia_id).options(*OPCOES_LOAD)
    )
    if not ocorrencia or ocorrencia.status == "cancelado":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ocorrência não encontrada",
        )
    return _arredondar_coordenadas(ocorrencia)


@router.patch("/{ocorrencia_id}", response_model=OcorrenciaOut)
def atualizar_ocorrencia(
    ocorrencia_id: int,
    dados: OcorrenciaUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Atualização parcial de dados da ocorrência com validações de chaves e titularidade."""
    ocorrencia = db.get(Ocorrencia, ocorrencia_id)
    if not ocorrencia or ocorrencia.status == "cancelado":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ocorrência não encontrada",
        )

    # Apenas o autor do chamado pode alterar os dados da ocorrência
    if ocorrencia.usuario_id != usuario_atual.id and usuario_atual.tipo_perfil != "ong":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas o autor do chamado pode alterar esta ocorrência",
        )

    dados_dict = dados.model_dump(exclude_unset=True)

    # Se estiver alterando o animal_id, valida se ele existe
    if "animal_id" in dados_dict and dados_dict["animal_id"] is not None:
        if not db.get(Animal, dados_dict["animal_id"]):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Animal informado não encontrado",
            )

    # Validação da máquina de status caso enviada no PATCH geral
    if "status" in dados_dict and dados_dict["status"] is not None:
        novo_status = dados_dict["status"]
        status_atual = ocorrencia.status
        if novo_status != status_atual:
            permitidos = TRANSOES_VALIDAS.get(status_atual, [])
            if novo_status not in permitidos:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Transição de status inválida: de '{status_atual}' para '{novo_status}'. Transições permitidas: {permitidos}.",
                )

    for campo, valor in dados_dict.items():
        setattr(ocorrencia, campo, valor)

    db.commit()
    db.refresh(ocorrencia)

    ocorrencia_completa = db.scalar(
        select(Ocorrencia).where(Ocorrencia.id == ocorrencia.id).options(*OPCOES_LOAD)
    )
    return _arredondar_coordenadas(ocorrencia_completa or ocorrencia)


@router.patch("/{ocorrencia_id}/status", response_model=OcorrenciaOut)
def atualizar_status(
    ocorrencia_id: int,
    dados: OcorrenciaStatusUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Atualiza exclusivamente o status respeitando a máquina de estados."""
    ocorrencia = db.get(Ocorrencia, ocorrencia_id)
    if not ocorrencia or ocorrencia.status == "cancelado":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ocorrência não encontrada",
        )

    status_atual = ocorrencia.status
    novo_status = dados.status

    if novo_status != status_atual:
        permitidos = TRANSOES_VALIDAS.get(status_atual, [])
        if novo_status not in permitidos:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Transição de status inválida: de '{status_atual}' para '{novo_status}'. Permitidos a partir de '{status_atual}': {permitidos}.",
            )

    ocorrencia.status = novo_status
    db.commit()
    db.refresh(ocorrencia)

    ocorrencia_completa = db.scalar(
        select(Ocorrencia).where(Ocorrencia.id == ocorrencia.id).options(*OPCOES_LOAD)
    )
    return _arredondar_coordenadas(ocorrencia_completa or ocorrencia)


@router.delete("/{ocorrencia_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_ocorrencia(
    ocorrencia_id: int,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Exclusão lógica e controlada da ocorrência (marca status como 'cancelado')."""
    ocorrencia = db.get(Ocorrencia, ocorrencia_id)
    if not ocorrencia or ocorrencia.status == "cancelado":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ocorrência não encontrada",
        )

    # Apenas o autor do chamado pode cancelar a ocorrência
    if ocorrencia.usuario_id != usuario_atual.id and usuario_atual.tipo_perfil != "ong":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas o autor do chamado pode cancelar esta ocorrência",
        )

    ocorrencia.status = "cancelado"
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
