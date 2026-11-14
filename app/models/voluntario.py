from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class DisponibilidadeVoluntario(Base):
    __tablename__ = "disponibilidade_voluntarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    tipo_ajuda: Mapped[str] = mapped_column(String(100))  # Transporte, Lar temporário
    regiao_atuacao: Mapped[str] = mapped_column(String(100))
    status_disponibilidade: Mapped[str | None] = mapped_column(String(30), default="disponivel")
