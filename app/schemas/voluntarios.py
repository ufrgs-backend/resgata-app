"""Schemas Pydantic de Disponibilidade de voluntários - Pessoa B."""
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class VoluntarioCreate(BaseModel):
    """Cadastro de disponibilidade de voluntários."""
    usuario_id: int
    tipo_ajuda: str = Field(max_length=100)  # Transporte, Lar temporário
    regiao_atuacao: str = Field(max_length=100)
    status_disponibilidade: str | None = Field(default="disponivel", max_length=30)

class VoluntarioUpdate(BaseModel):
    """PATCH: todos os campos opcionais."""   
    tipo_ajuda: str | None = Field(default=None, max_length=100)
    regiao_atuacao: str | None = Field(default=None, max_length=100)
    status_disponibilidade: str | None = Field(default=None, max_length=30)


class VoluntarioOut(BaseModel):
    """O que a API devolve."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    tipo_ajuda: str
    regiao_atuacao: str
    status_disponibilidade: str | None
