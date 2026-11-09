from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db, engine
from app import models

# Cria as tabelas caso não existam
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Resgata App API",
    description="API para gestão de resgates, doações e adoção de animais",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"mensagem": "API do Resgata App está a rodar com sucesso!"}

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        # Executa uma consulta simples para testar a conexão com o Neon.tech
        db.execute(text("SELECT 1"))
        return {"status": "sucesso", "banco_de_dados": "Conectado ao Neon.tech!"}
    except Exception as e:
        return {"status": "erro", "detalhe": str(e)}