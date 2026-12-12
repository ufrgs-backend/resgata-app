"""Schemas Pydantic de Campanhas de doação - Pessoa B."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

StatusCampanha = Literal["aberta", "concluida"]
StatusItem = Literal["em_falta", "atendido"]


class ItemCampanhaCreate(BaseModel):
    nome_item: str = Field(min_length=1, max_length=100)


class ItemCampanhaUpdate(BaseModel):
    status_item: StatusItem


class ItemCampanhaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campanha_id: int
    nome_item: str
    status_item: str | None


class CampanhaCreate(BaseModel):
    usuario_id: int
    titulo: str = Field(min_length=2, max_length=100)
    descricao: str
    meta_arrecadacao: Decimal | None = None
    prazo: date | None = None
    itens: list[ItemCampanhaCreate] = []


class CampanhaUpdate(BaseModel):
    valor_arrecadado: Decimal | None = None
    status: StatusCampanha | None = None


class CampanhaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    titulo: str
    descricao: str
    meta_arrecadacao: Decimal | None
    valor_arrecadado: Decimal | None
    status: str
    prazo: date | None
    data_criacao: datetime | None
    itens: list[ItemCampanhaOut] = []
