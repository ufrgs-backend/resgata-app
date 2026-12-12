from datetime import datetime

from sqlalchemy import ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Tarefa(Base):
    __tablename__ = "tarefas"

    id: Mapped[int] = mapped_column(primary_key=True)
    ocorrencia_id: Mapped[int | None] = mapped_column(ForeignKey("ocorrencias.id"))
    animal_id: Mapped[int | None] = mapped_column(ForeignKey("animais.id"))
    responsavel_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    titulo: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[str | None] = mapped_column(Text)
    prioridade: Mapped[str | None] = mapped_column(String(20), default="media")  # baixa, media, alta
    status: Mapped[str | None] = mapped_column(String(50), default="pendente")  # pendente, concluida
    prazo: Mapped[datetime | None]
    data_criacao: Mapped[datetime | None] = mapped_column(server_default=func.now())
