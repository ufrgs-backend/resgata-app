# Importa todos os models para o SQLAlchemy conhecer as tabelas.
from app.models.usuario import Usuario
from app.models.animal import Animal, FotoAnimal
from app.models.ocorrencia import Ocorrencia
from app.models.adocao import AnuncioAdocao
from app.models.campanha import CampanhaDoacao, ItemCampanha
from app.models.voluntario import DisponibilidadeVoluntario
from app.models.tarefa import Tarefa

__all__ = [
    "Usuario", "Animal", "FotoAnimal", "Ocorrencia", "AnuncioAdocao",
    "CampanhaDoacao", "ItemCampanha", "DisponibilidadeVoluntario", "Tarefa",
]
