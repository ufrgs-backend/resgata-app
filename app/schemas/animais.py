from datetime import datetime
from typing import Literal, TypeAlias
from pydantic import BaseModel, ConfigDict, Field

# Valores fixos permitidos conforme o banco de dados
Especie: TypeAlias = Literal["Cachorro", "Gato", "Outros"]
Genero: TypeAlias = Literal["Macho", "Femea"]
Porte: TypeAlias = Literal["pequeno", "medio", "grande"]


# --- FOTOS ---
class FotoCreate(BaseModel):
    """Schema para adicionar uma nova foto avulsa (POST /animais/{id}/fotos)."""

    foto_url: str = Field(min_length=5, max_length=255)


class FotoUpdate(BaseModel):
    """Schema para substituir uma única foto existente (PATCH /animais/{id}/fotos/{foto_id})."""

    foto_url: str = Field(min_length=5, max_length=255)


class FotoOut(BaseModel):
    """Schema para devolver os dados de uma foto individual (id e URL)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    foto_url: str


# --- ANIMAL ---
class AnimalCreate(BaseModel):
    """O que a API exige e aceita ao cadastrar um animal (POST /animais)."""

    usuario_id: int
    especie: Especie
    nome: str | None = Field(default=None, max_length=100)
    raca: str | None = Field(default=None, max_length=50)
    idade_aprox: str | None = Field(default=None, max_length=50)
    genero: Genero | None = None
    porte: Porte | None = None
    vacinado: bool = False
    castrado: bool = False
    descricao: str | None = None
    fotos: list[str] = Field(
        min_length=1,
        max_length=10,
        description="Lista de URLs de fotos. Mínimo 1 e máximo 10 fotos.",
    )


class AnimalUpdate(BaseModel):
    """O que pode ser alterado na edição do animal (PATCH /animais/{id})."""

    especie: Especie | None = None
    nome: str | None = Field(default=None, max_length=100)
    raca: str | None = Field(default=None, max_length=50)
    idade_aprox: str | None = Field(default=None, max_length=50)
    genero: Genero | None = None
    porte: Porte | None = None
    vacinado: bool | None = None
    castrado: bool | None = None
    descricao: str | None = None
    fotos: list[str] | None = Field(
        default=None,
        max_length=10,
        description="Substitui a galeria inteira (máximo 10 fotos).",
    )  # Substitui a galeria inteira (máximo 10 fotos).


class AnimalOut(BaseModel):
    """O que a API devolve ao consultar ou criar o animal (GET e POST)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str | None
    especie: str
    raca: str | None
    idade_aprox: str | None
    genero: str | None
    porte: str | None
    vacinado: bool
    castrado: bool
    descricao: str | None
    usuario_id: int
    data_criacao: datetime | None
    fotos: list[FotoOut] = []
