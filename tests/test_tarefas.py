"""Testes da rota /tarefas: autenticacao, criacao, vinculos, filtros, atrasos e status."""

from datetime import datetime, timedelta, timezone


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _dados_tarefa(titulo="Acompanhamento operacional", **extra):
    base = {
        "titulo": titulo,
        "prioridade": "media",
    }
    base.update(extra)
    return base


def test_criar_tarefa_sem_token_retorna_401(client):
    resposta = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Sem token", ocorrencia_id=1),
    )
    assert resposta.status_code == 401


def test_criar_tarefa_vinculada_a_ocorrencia(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": usuario["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers,
    )
    assert res_oco.status_code == 201
    oco_id = res_oco.json()["id"]

    res_tarefa = client.post(
        "/tarefas",
        json=_dados_tarefa(
            titulo="Apoio na triagem",
            ocorrencia_id=oco_id,
            responsavel_id=usuario["id"],
            prioridade="alta",
        ),
        headers=headers,
    )
    assert res_tarefa.status_code == 201
    corpo = res_tarefa.json()
    assert corpo["titulo"] == "Apoio na triagem"
    assert corpo["ocorrencia_id"] == oco_id
    assert corpo["responsavel_id"] == usuario["id"]
    assert corpo["status"] == "pendente"
    assert corpo["prioridade"] == "alta"


def test_criar_tarefa_sem_nenhum_vinculo_retorna_400(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    resposta = client.post(
        "/tarefas",
        json={
            "titulo": "Tarefa sem vinculo",
            "prioridade": "baixa",
        },
        headers=headers,
    )
    assert resposta.status_code == 400
    assert "vinculada" in resposta.json()["detail"].lower()


def test_criar_tarefa_com_ocorrencia_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    resposta = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Checagem", ocorrencia_id=9999),
        headers=headers,
    )
    assert resposta.status_code == 404


def test_criar_tarefa_com_responsavel_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": usuario["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers,
    )
    oco_id = res_oco.json()["id"]

    resposta = client.post(
        "/tarefas",
        json=_dados_tarefa(
            titulo="Checagem", ocorrencia_id=oco_id, responsavel_id=9999
        ),
        headers=headers,
    )
    assert resposta.status_code == 404


def test_listar_tarefas_com_filtros(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": usuario["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers,
    )
    oco_id = res_oco.json()["id"]

    client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="T1", ocorrencia_id=oco_id, prioridade="alta"),
        headers=headers,
    )
    client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="T2", ocorrencia_id=oco_id, prioridade="baixa"),
        headers=headers,
    )

    res_alta = client.get("/tarefas", params={"prioridade": "alta"}, headers=headers)
    assert res_alta.status_code == 200
    corpo = res_alta.json()
    assert len(corpo) == 1
    assert corpo[0]["titulo"] == "T1"


def test_listar_tarefas_atrasadas(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": usuario["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers,
    )
    oco_id = res_oco.json()["id"]

    # Tarefa atrasada (ontem)
    ontem = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Atrasada", ocorrencia_id=oco_id, prazo=ontem),
        headers=headers,
    )

    # Tarefa no prazo (amanha)
    amanha = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="No prazo", ocorrencia_id=oco_id, prazo=amanha),
        headers=headers,
    )

    res_atrasadas = client.get(
        "/tarefas", params={"atrasadas": "true"}, headers=headers
    )
    assert res_atrasadas.status_code == 200
    corpo = res_atrasadas.json()
    assert len(corpo) == 1
    assert corpo[0]["titulo"] == "Atrasada"


def test_atualizar_e_concluir_tarefa(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": usuario["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers,
    )
    oco_id = res_oco.json()["id"]

    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Acompanhamento inicial", ocorrencia_id=oco_id),
        headers=headers,
    ).json()

    res_patch = client.patch(
        f"/tarefas/{criada['id']}",
        json={
            "status": "concluida",
            "descricao": "Procedimento finalizado com sucesso",
        },
        headers=headers,
    )
    assert res_patch.status_code == 200
    assert res_patch.json()["status"] == "concluida"
    assert res_patch.json()["descricao"] == "Procedimento finalizado com sucesso"


def test_atualizar_tarefa_de_outro_usuario_retorna_403(client, criar_usuario):
    dono = criar_usuario()
    outro = criar_usuario()
    headers_dono = _auth_headers(client, dono["email"])
    headers_outro = _auth_headers(client, outro["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": dono["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers_dono,
    )
    oco_id = res_oco.json()["id"]
    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Tarefa do dono", ocorrencia_id=oco_id),
        headers=headers_dono,
    ).json()

    resposta = client.patch(
        f"/tarefas/{criada['id']}", json={"status": "concluida"}, headers=headers_outro
    )

    assert resposta.status_code == 403


def test_atualizar_tarefa_pelo_responsavel_designado(client, criar_usuario):
    dono = criar_usuario()
    responsavel = criar_usuario(tipo_perfil="voluntario")
    headers_dono = _auth_headers(client, dono["email"])
    headers_responsavel = _auth_headers(client, responsavel["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": dono["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers_dono,
    )
    oco_id = res_oco.json()["id"]
    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(
            titulo="Tarefa com responsável", ocorrencia_id=oco_id, responsavel_id=responsavel["id"]
        ),
        headers=headers_dono,
    ).json()

    # Mesmo não sendo o autor da ocorrência, o responsável designado pode concluir a tarefa
    resposta = client.patch(
        f"/tarefas/{criada['id']}", json={"status": "concluida"}, headers=headers_responsavel
    )

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "concluida"


def test_voluntario_pode_se_autoatribuir_a_tarefa_em_aberto(client, criar_usuario):
    dono = criar_usuario()
    voluntario = criar_usuario(tipo_perfil="voluntario")
    headers_dono = _auth_headers(client, dono["email"])
    headers_voluntario = _auth_headers(client, voluntario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": dono["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers_dono,
    )
    oco_id = res_oco.json()["id"]
    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Tarefa em aberto", ocorrencia_id=oco_id),
        headers=headers_dono,
    ).json()
    assert criada["responsavel_id"] is None

    # O voluntário não tem nenhum vínculo prévio com a ocorrência, mas pode
    # "pegar" a tarefa porque ela ainda não tem responsável.
    resposta = client.patch(
        f"/tarefas/{criada['id']}",
        json={"responsavel_id": voluntario["id"]},
        headers=headers_voluntario,
    )

    assert resposta.status_code == 200
    assert resposta.json()["responsavel_id"] == voluntario["id"]


def test_autoatribuicao_nao_funciona_se_tarefa_ja_tem_responsavel(client, criar_usuario):
    dono = criar_usuario()
    responsavel = criar_usuario(tipo_perfil="voluntario")
    outro_voluntario = criar_usuario(tipo_perfil="voluntario")
    headers_dono = _auth_headers(client, dono["email"])
    headers_outro = _auth_headers(client, outro_voluntario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": dono["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers_dono,
    )
    oco_id = res_oco.json()["id"]
    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(
            titulo="Já tem responsável", ocorrencia_id=oco_id, responsavel_id=responsavel["id"]
        ),
        headers=headers_dono,
    ).json()

    resposta = client.patch(
        f"/tarefas/{criada['id']}",
        json={"responsavel_id": outro_voluntario["id"]},
        headers=headers_outro,
    )

    assert resposta.status_code == 403


def test_remover_tarefa_de_outro_usuario_retorna_403(client, criar_usuario):
    dono = criar_usuario()
    outro = criar_usuario()
    headers_dono = _auth_headers(client, dono["email"])
    headers_outro = _auth_headers(client, outro["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": dono["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers_dono,
    )
    oco_id = res_oco.json()["id"]
    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Tarefa do dono", ocorrencia_id=oco_id),
        headers=headers_dono,
    ).json()

    resposta = client.delete(f"/tarefas/{criada['id']}", headers=headers_outro)

    assert resposta.status_code == 403


def test_remover_tarefa_sucesso(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    res_oco = client.post(
        "/ocorrencias",
        json={
            "usuario_id": usuario["id"],
            "tipo": "resgate",
            "localizacao_texto": "Porto Alegre - RS",
        },
        headers=headers,
    )
    oco_id = res_oco.json()["id"]

    criada = client.post(
        "/tarefas",
        json=_dados_tarefa(titulo="Registro temporario", ocorrencia_id=oco_id),
        headers=headers,
    ).json()

    res_del = client.delete(f"/tarefas/{criada['id']}", headers=headers)
    assert res_del.status_code == 204

    res_get = client.get(f"/tarefas/{criada['id']}", headers=headers)
    assert res_get.status_code == 404
