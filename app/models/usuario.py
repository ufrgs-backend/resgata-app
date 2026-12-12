from datetime import datetime

from sqlalchemy import String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    tipo_perfil: Mapped[str] = mapped_column(String(50))  # comum, voluntario, ong
    telefone: Mapped[str | None] = mapped_column(String(20))
    foto_url: Mapped[str | None] = mapped_column(String(255))
    data_criacao: Mapped[datetime | None] = mapped_column(server_default=func.now())
