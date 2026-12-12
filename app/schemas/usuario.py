from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

TipoPerfil = Literal["comum", "voluntario", "ong"]


class UsuarioCreate(BaseModel):
    """O que o cliente envia no POST /usuarios."""
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=6, max_length=100)
    tipo_perfil: TipoPerfil = "comum"
    telefone: str | None = Field(default=None, max_length=20)
    foto_url: str | None = Field(default=None, max_length=255)


class UsuarioUpdate(BaseModel):
    """PATCH: todos os campos opcionais."""
    nome: str | None = Field(default=None, min_length=2, max_length=100)
    telefone: str | None = Field(default=None, max_length=20)
    foto_url: str | None = Field(default=None, max_length=255)


class UsuarioOut(BaseModel):
    """O que a API devolve. Nunca devolve senha_hash."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr
    tipo_perfil: str
    telefone: str | None
    foto_url: str | None
    data_criacao: datetime | None
