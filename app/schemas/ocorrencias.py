"""Schemas Pydantic de Ocorrências (perdido/encontrado/resgate) - Pessoa A.
Alinhado rigorosamente à modelagem do banco de dados e diretrizes da UFRGS.
"""

from datetime import datetime
from typing import Literal, TypeAlias
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.animais import AnimalOut

# Tipos restritos conforme CHECK/valores do banco de dados
TipoOcorrencia: TypeAlias = Literal["perdido", "encontrado", "resgate"]
StatusOcorrencia: TypeAlias = Literal[
    "pendente", "em_atendimento", "concluido", "cancelado"
]


class UsuarioContatoOut(BaseModel):
    """Dados de contato essenciais do autor do chamado para resgate/busca."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    telefone: str | None
    email: EmailStr | None = None


class OcorrenciaCreate(BaseModel):
    """Schema de entrada para cadastro de pet perdido, encontrado ou resgate (POST /ocorrencias)."""

    usuario_id: int = Field(
        description="ID do usuário que está abrindo a ocorrência (NOT NULL)."
    )
    tipo: TipoOcorrencia = Field(
        description="Classificação da ocorrência: 'perdido', 'encontrado' ou 'resgate'."
    )
    localizacao_texto: str = Field(
        min_length=3,
        max_length=255,
        description="Endereço aproximado, bairro ou ponto de referência (ex: Cidade Baixa, Porto Alegre - RS).",
    )
    animal_id: int | None = Field(
        default=None,
        description="ID do animal vinculado no sistema (opcional no momento da abertura).",
    )
    latitude: float | None = Field(
        default=None,
        ge=-90.0,
        le=90.0,
        description="Coordenada geográfica de latitude (-90 a 90).",
    )
    longitude: float | None = Field(
        default=None,
        ge=-180.0,
        le=180.0,
        description="Coordenada geográfica de longitude (-180 a 180).",
    )
    data_ocorrencia: datetime | None = Field(
        default=None,
        description="Data e hora do fato. Se omitido, o banco utiliza o momento atual (now()).",
    )


class OcorrenciaUpdate(BaseModel):
    """Schema para edição parcial da ocorrência (PATCH /ocorrencias/{id})."""

    tipo: TipoOcorrencia | None = None
    status: StatusOcorrencia | None = None
    localizacao_texto: str | None = Field(default=None, min_length=3, max_length=255)
    animal_id: int | None = None
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)
    data_ocorrencia: datetime | None = None


class OcorrenciaStatusUpdate(BaseModel):
    """Schema específico para a rota de transição de status (PATCH /ocorrencias/{id}/status)."""

    status: StatusOcorrencia = Field(
        description="Novo status da ocorrência (respeitando a máquina de estados: pendente -> em_atendimento -> concluido)."
    )


class OcorrenciaOut(BaseModel):
    """Schema de saída padrão com dados da ocorrência, autor do chamado e animal completo."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    animal_id: int | None
    tipo: str
    status: str
    localizacao_texto: str
    latitude: float | None
    longitude: float | None
    data_ocorrencia: datetime | None

    # Novos objetos aninhados (resolvidos via selectinload)
    autor: UsuarioContatoOut | None = Field(
        default=None,
        validation_alias="usuario",
        description="Nome e telefone de quem abriu o chamado para contato",
    )
    animal: AnimalOut | None = Field(
        default=None,
        description="Dados completos do animal (nome, porte, fotos, etc.)",
    )
