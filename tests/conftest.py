"""Configuração compartilhada dos testes.

pytest carrega este arquivo automaticamente (não precisa importar).
Toda função abaixo marcada com @pytest.fixture é um "ingrediente" que um
teste pode pedir como parâmetro - o pytest injeta o valor na hora.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app

# Banco SQLite em memória, só para os testes.
# StaticPool mantém a MESMA conexão aberta durante todo o teste - sem isso,
# cada acesso abriria um banco em memória novo e vazio.
engine_teste = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessionTeste = sessionmaker(bind=engine_teste, autoflush=False, autocommit=False)


@pytest.fixture
def db_session():
    """Cria todas as tabelas, entrega uma sessão para o teste usar e
    depois derruba tudo - cada teste começa com o banco limpo."""
    Base.metadata.create_all(bind=engine_teste)
    session = SessionTeste()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine_teste)


@pytest.fixture
def client(db_session):
    """Cliente HTTP que chama a API em memória (sem subir servidor real).
    Troca a dependência get_db da aplicação pela sessão de teste."""

    def get_db_override():
        yield db_session

    app.dependency_overrides[get_db] = get_db_override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
