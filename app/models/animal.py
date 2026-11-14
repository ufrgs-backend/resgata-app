from datetime import datetime

from sqlalchemy import ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Animal(Base):
    __tablename__ = "animais"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str | None] = mapped_column(String(100))  # nulo se resgate desconhecido
    especie: Mapped[str] = mapped_column(String(50))  # Cachorro, Gato, Outros
    raca: Mapped[str | None] = mapped_column(String(50))
    genero: Mapped[str | None] = mapped_column(String(20))  # Macho, Femea
    porte: Mapped[str | None] = mapped_column(String(20))  # pequeno, medio, grande
    idade_aprox: Mapped[str | None] = mapped_column(String(50))
    vacinado: Mapped[bool | None] = mapped_column(default=False)
    castrado: Mapped[bool | None] = mapped_column(default=False)
    descricao: Mapped[str | None] = mapped_column(Text)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    data_criacao: Mapped[datetime | None] = mapped_column(server_default=func.now())

    fotos: Mapped[list["FotoAnimal"]] = relationship(back_populates="animal", cascade="all, delete-orphan")


class FotoAnimal(Base):
    __tablename__ = "fotos_animais"

    id: Mapped[int] = mapped_column(primary_key=True)
    animal_id: Mapped[int] = mapped_column(ForeignKey("animais.id"))
    foto_url: Mapped[str] = mapped_column(String(255))

    animal: Mapped[Animal] = relationship(back_populates="fotos")
