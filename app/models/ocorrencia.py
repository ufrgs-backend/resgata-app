from datetime import datetime

from sqlalchemy import ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Ocorrencia(Base):
    __tablename__ = "ocorrencias"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    animal_id: Mapped[int | None] = mapped_column(ForeignKey("animais.id"))
    tipo: Mapped[str] = mapped_column(String(50))  # perdido, encontrado, resgate
    status: Mapped[str] = mapped_column(String(50), server_default="pendente")
    localizacao_texto: Mapped[str] = mapped_column(String(255))
    latitude: Mapped[float | None]
    longitude: Mapped[float | None]
    data_ocorrencia: Mapped[datetime | None] = mapped_column(server_default=func.now())
