from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CampanhaDoacao(Base):
    __tablename__ = "campanhas_doacao"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    titulo: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[str] = mapped_column(Text)
    meta_arrecadacao: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    valor_arrecadado: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), default=0)
    status: Mapped[str] = mapped_column(String(50), server_default="aberta")  # aberta, concluida
    prazo: Mapped[date | None]
    data_criacao: Mapped[datetime | None] = mapped_column(server_default=func.now())

    itens: Mapped[list["ItemCampanha"]] = relationship(back_populates="campanha", cascade="all, delete-orphan")


class ItemCampanha(Base):
    __tablename__ = "itens_campanha"

    id: Mapped[int] = mapped_column(primary_key=True)
    campanha_id: Mapped[int] = mapped_column(ForeignKey("campanhas_doacao.id"))
    nome_item: Mapped[str] = mapped_column(String(100))
    status_item: Mapped[str | None] = mapped_column(String(30), default="em_falta")  # em_falta, atendido

    campanha: Mapped[CampanhaDoacao] = relationship(back_populates="itens")
