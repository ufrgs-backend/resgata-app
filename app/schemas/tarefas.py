"""Schemas Pydantic de Tarefas de cuidado - Pessoa A."""

from datetime import datetime
from typing import Literal, TypeAlias
from pydantic import BaseModel, ConfigDict, Field

PrioridadeTarefa: TypeAlias = Literal["baixa", "media", "alta"]
StatusTarefa: TypeAlias = Literal["pendente", "concluida"]


class TarefaCreate(BaseModel):
    """Schema para criação de uma nova tarefa de cuidado (POST /tarefas).
    Regra de negócio: deve ser vinculada a pelo menos uma ocorrência ou animal.
    """

    ocorrencia_id: int | None = Field(
        default=None,
        description="ID da ocorrência vinculada (opcional se animal_id for informado).",
    )
    animal_id: int | None = Field(
        default=None,
        description="ID do animal vinculado (opcional se ocorrencia_id for informado).",
    )
    responsavel_id: int | None = Field(
        default=None,
        description="ID do usuário/voluntário responsável pela execução da tarefa.",
    )
    titulo: str = Field(
        min_length=2,
        max_length=100,
        description="Título objetivo da tarefa (ex: Levar ao veterinário para vacinação).",
    )
    descricao: str | None = Field(
        default=None,
        description="Detalhamento das instruções de cuidado, endereço ou orientações médicas.",
    )
    prioridade: PrioridadeTarefa = Field(
        default="media",
        description="Nível de prioridade da tarefa: 'baixa', 'media' ou 'alta'.",
    )
    prazo: datetime | None = Field(
        default=None,
        description="Data e horário limite para a conclusão da tarefa.",
    )


class TarefaUpdate(BaseModel):
    """Schema para edição parcial de tarefa (PATCH /tarefas/{id})."""

    ocorrencia_id: int | None = None
    animal_id: int | None = None
    responsavel_id: int | None = None
    titulo: str | None = Field(default=None, min_length=2, max_length=100)
    descricao: str | None = None
    prioridade: PrioridadeTarefa | None = None
    status: StatusTarefa | None = None
    prazo: datetime | None = None


class TarefaOut(BaseModel):
    """Schema de saída completo da tarefa."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    ocorrencia_id: int | None
    animal_id: int | None
    responsavel_id: int | None
    titulo: str
    descricao: str | None
    prioridade: str
    status: str
    prazo: datetime | None
    data_criacao: datetime | None
