from sqlalchemy import Column, Integer, String, Text, Boolean, Float, DateTime, ForeignKey, Numeric, Date
from sqlalchemy.sql import func
from app.database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    tipo_perfil = Column(String(50), nullable=False)
    telefone = Column(String(20))
    foto_url = Column(String(255))
    data_criacao = Column(DateTime(timezone=True), server_default=func.now())

class Animal(Base):
    __tablename__ = "animais"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100))
    especie = Column(String(50), nullable=False)
    raca = Column(String(50))
    genero = Column(String(20))
    porte = Column(String(20))
    idade_aprox = Column(String(50))
    vacinado = Column(Boolean, default=False)
    castrado = Column(Boolean, default=False)
    descricao = Column(Text)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    data_criacao = Column(DateTime(timezone=True), server_default=func.now())