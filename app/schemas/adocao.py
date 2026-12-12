"""Schemas Pydantic de Anúncios de adoção - Pessoa B."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AnuncioAdocaoCreate(BaseModel):
    animal_id: int
    responsavel_id: int
    criterios_adocao: str | None = None


class AnuncioAdocaoUpdate(BaseModel):
    criterios_adocao: str | None = Field(default=None)


class AnuncioAdocaoStatusUpdate(BaseModel):
    status: str = Field(max_length=50)


class FotoAnimalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    foto_url: str


class AnimalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str | None
    especie: str
    raca: str | None
    genero: str | None
    porte: str | None
    idade_aprox: str | None
    vacinado: bool | None
    castrado: bool | None
    descricao: str | None
    fotos: list[FotoAnimalOut]


class AnuncioAdocaoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    animal_id: int
    responsavel_id: int
    status: str
    criterios_adocao: str | None
    data_criacao: datetime | None


class AnuncioAdocaoDetalheOut(AnuncioAdocaoOut):
    animal: AnimalOut
