"""Rotas de Tarefas de cuidado - RESPONSÁVEL: Pessoa A.
Compatível com a autenticação JWT do PR #14 e a suíte de testes do PR #15.
Implementação completa com proteção por token, validação de vínculo essencial,
integridade referencial, filtros de status, prioridade, responsável e tarefas atrasadas.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.animal import Animal
from app.models.ocorrencia import Ocorrencia
from app.models.tarefa import Tarefa
from app.models.usuario import Usuario
from app.schemas.tarefas import TarefaCreate, TarefaOut, TarefaUpdate

router = APIRouter(
    prefix="/tarefas",
    tags=["Tarefas de cuidado"],
    dependencies=[Depends(get_current_user)],
)


def _verificar_titularidade(tarefa: Tarefa, usuario_atual: Usuario, db: Session) -> None:
    """Pode alterar a tarefa: o responsável por ela, quem é dono da ocorrência ou do
    animal vinculado, ou um usuário 'ong' (como moderador)."""
    if usuario_atual.tipo_perfil == "ong":
        return
    if tarefa.responsavel_id == usuario_atual.id:
        return
    if tarefa.ocorrencia_id:
        ocorrencia = db.get(Ocorrencia, tarefa.ocorrencia_id)
        if ocorrencia and ocorrencia.usuario_id == usuario_atual.id:
            return
    if tarefa.animal_id:
        animal = db.get(Animal, tarefa.animal_id)
        if animal and animal.usuario_id == usuario_atual.id:
            return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Apenas o responsável pela tarefa ou pelo caso/animal vinculado pode alterá-la",
    )


@router.post("", response_model=TarefaOut, status_code=status.HTTP_201_CREATED)
def criar_tarefa(dados: TarefaCreate, db: Session = Depends(get_db)):
    """Cadastra uma tarefa de cuidado.
    Regra Essencial: É obrigatório vincular a pelo menos uma ocorrencia_id ou animal_id.
    """
    # 1. Validação do vínculo obrigatório
    if not dados.ocorrencia_id and not dados.animal_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A tarefa deve estar vinculada a pelo menos uma ocorrência (ocorrencia_id) ou a um animal (animal_id).",
        )

    # 2. Validação de FK: ocorrencia_id
    ocorrencia = None
    if dados.ocorrencia_id:
        ocorrencia = db.get(Ocorrencia, dados.ocorrencia_id)
        if not ocorrencia:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ocorrência vinculada não encontrada",
            )

    # 3. Validação de FK: animal_id
    if dados.animal_id and not db.get(Animal, dados.animal_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Animal vinculado não encontrado",
        )

    # 4. Validação de FK: responsavel_id
    if dados.responsavel_id and not db.get(Usuario, dados.responsavel_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário responsável não encontrado",
        )

    dados_dict = dados.model_dump()
    # Se a tarefa foi vinculada a uma ocorrência e não veio com animal_id próprio,
    # herda o animal já identificado naquela ocorrência (quando houver).
    if ocorrencia and not dados_dict.get("animal_id"):
        dados_dict["animal_id"] = ocorrencia.animal_id

    tarefa = Tarefa(**dados_dict)
    db.add(tarefa)
    db.commit()
    db.refresh(tarefa)
    return tarefa


@router.get("", response_model=list[TarefaOut])
def listar_tarefas(
    status: str | None = None,
    prioridade: str | None = None,
    responsavel_id: int | None = None,
    ocorrencia_id: int | None = None,
    animal_id: int | None = None,
    atrasadas: bool = False,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Lista tarefas com paginação e suporte a múltiplos filtros.
    O filtro `atrasadas=true` retorna apenas tarefas pendentes cujo prazo já expirou.
    """
    consulta = select(Tarefa).order_by(Tarefa.id).offset(skip).limit(limit)

    if status:
        consulta = consulta.where(Tarefa.status == status)

    if prioridade:
        consulta = consulta.where(Tarefa.prioridade == prioridade)

    if responsavel_id is not None:
        consulta = consulta.where(Tarefa.responsavel_id == responsavel_id)

    if ocorrencia_id is not None:
        consulta = consulta.where(Tarefa.ocorrencia_id == ocorrencia_id)

    if animal_id is not None:
        consulta = consulta.where(Tarefa.animal_id == animal_id)

    if atrasadas:
        agora = datetime.now(timezone.utc)
        consulta = consulta.where(
            Tarefa.status == "pendente",
            Tarefa.prazo.is_not(None),
            Tarefa.prazo < agora,
        )

    return db.scalars(consulta).all()


@router.get("/{tarefa_id}", response_model=TarefaOut)
def obter_tarefa(tarefa_id: int, db: Session = Depends(get_db)):
    """Retorna os dados detalhados de uma tarefa específica por ID."""
    tarefa = db.get(Tarefa, tarefa_id)
    if not tarefa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarefa não encontrada",
        )
    return tarefa


@router.patch("/{tarefa_id}", response_model=TarefaOut)
def atualizar_tarefa(
    tarefa_id: int,
    dados: TarefaUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Atualiza campos da tarefa, como responsável, prioridade, prazo ou status (ex: concluida)."""
    tarefa = db.get(Tarefa, tarefa_id)
    if not tarefa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarefa não encontrada",
        )

    dados_dict = dados.model_dump(exclude_unset=True)

    # Exceção: tarefa ainda sem responsável, e o próprio usuário está se
    # atribuindo a ela ("pegar" uma tarefa em aberto) — libera mesmo sem
    # vínculo prévio com a ocorrência/animal.
    autoatribuicao = (
        tarefa.responsavel_id is None
        and dados_dict.get("responsavel_id") == usuario_atual.id
    )
    if not autoatribuicao:
        _verificar_titularidade(tarefa, usuario_atual, db)

    # Validações de integridade referencial caso alteradas
    if "ocorrencia_id" in dados_dict and dados_dict["ocorrencia_id"] is not None:
        if not db.get(Ocorrencia, dados_dict["ocorrencia_id"]):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ocorrência informada não encontrada",
            )

    if "animal_id" in dados_dict and dados_dict["animal_id"] is not None:
        if not db.get(Animal, dados_dict["animal_id"]):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Animal informado não encontrado",
            )

    if "responsavel_id" in dados_dict and dados_dict["responsavel_id"] is not None:
        if not db.get(Usuario, dados_dict["responsavel_id"]):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuário responsável não encontrado",
            )

    # Garante que a tarefa não fique sem nenhum vínculo
    novo_ocorrencia = dados_dict.get("ocorrencia_id", tarefa.ocorrencia_id)
    novo_animal = dados_dict.get("animal_id", tarefa.animal_id)
    if not novo_ocorrencia and not novo_animal:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A tarefa não pode ficar sem nenhum vínculo (ocorrencia_id ou animal_id).",
        )

    for campo, valor in dados_dict.items():
        setattr(tarefa, campo, valor)

    db.commit()
    db.refresh(tarefa)
    return tarefa


@router.delete("/{tarefa_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_tarefa(
    tarefa_id: int,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """Exclui uma tarefa de cuidado do sistema."""
    tarefa = db.get(Tarefa, tarefa_id)
    if not tarefa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarefa não encontrada",
        )
    _verificar_titularidade(tarefa, usuario_atual, db)

    db.delete(tarefa)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
