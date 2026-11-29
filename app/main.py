from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.routers import adocao, animais, auth, campanhas, ocorrencias, tarefas, usuarios, voluntarios

app = FastAPI(
    title=settings.APP_NAME,
    description="API da plataforma colaborativa de proteção animal RESGATA.",
    version="0.1.0",
)

# Autenticação (login) / Base / Pessoa A e B juntos
app.include_router(auth.router)
app.include_router(usuarios.router)
# Pessoa A
app.include_router(animais.router)
app.include_router(ocorrencias.router)
app.include_router(tarefas.router)
# Pessoa B
app.include_router(adocao.router)
app.include_router(campanhas.router)
app.include_router(voluntarios.router)


@app.get("/health", tags=["Sistema"])
def health(db: Session = Depends(get_db)):
    """Confere se a API está no ar e se o banco responde."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "banco": "conectado"}
