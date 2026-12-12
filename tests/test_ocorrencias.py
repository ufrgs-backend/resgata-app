"""Testes da rota /ocorrencias: autenticacao, cadastro, filtros, mapa, maquina de status e privacidade."""


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _payload_ocorrencia(usuario_id, **extra):
    base = {
        "usuario_id": usuario_id,
        "tipo": "resgate",
        "localizacao_texto": "Cidade Baixa, Porto Alegre - RS",
        "latitude": -30.038123,
        "longitude": -51.223456,
    }
    base.update(extra)
    return base


def test_criar_ocorrencia_sem_token_retorna_401(client):
    resposta = client.post("/ocorrencias", json=_payload_ocorrencia(1))
    assert resposta.status_code == 401


def test_criar_ocorrencia_sucesso(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    resposta = client.post(
        "/ocorrencias", json=_payload_ocorrencia(usuario["id"]), headers=headers
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["tipo"] == "resgate"
    assert corpo["status"] == "pendente"
    assert corpo["usuario_id"] == usuario["id"]
    # Validação da regra de privacidade (3 casas decimais)
    assert corpo["latitude"] == -30.038
    assert corpo["longitude"] == -51.223


def test_criar_ocorrencia_para_outro_usuario_retorna_403(client, criar_usuario):
    u1 = criar_usuario()
    u2 = criar_usuario()
    headers_u1 = _auth_headers(client, u1["email"])

    resposta = client.post(
        "/ocorrencias", json=_payload_ocorrencia(u2["id"]), headers=headers_u1
    )
    assert resposta.status_code == 403


def test_listar_ocorrencias_filtro_usuario(client, criar_usuario):
    u1 = criar_usuario()
    u2 = criar_usuario()
    h1 = _auth_headers(client, u1["email"])
    h2 = _auth_headers(client, u2["email"])

    client.post("/ocorrencias", json=_payload_ocorrencia(u1["id"]), headers=h1)
    client.post("/ocorrencias", json=_payload_ocorrencia(u2["id"]), headers=h2)

    resposta = client.get("/ocorrencias", params={"usuario_id": u1["id"]}, headers=h1)
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert len(corpo) == 1
    assert corpo[0]["usuario_id"] == u1["id"]


def test_transicao_de_status_maquina_estados(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/ocorrencias", json=_payload_ocorrencia(usuario["id"]), headers=headers
    ).json()

    # Transição permitida: pendente -> em_atendimento
    r1 = client.patch(
        f"/ocorrencias/{criado['id']}/status",
        json={"status": "em_atendimento"},
        headers=headers,
    )
    assert r1.status_code == 200
    assert r1.json()["status"] == "em_atendimento"

    # Transição proibida: tentar voltar para pendente (409 Conflict)
    r2 = client.patch(
        f"/ocorrencias/{criado['id']}/status",
        json={"status": "pendente"},
        headers=headers,
    )
    assert r2.status_code == 409


def test_remover_ocorrencia_soft_delete(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/ocorrencias", json=_payload_ocorrencia(usuario["id"]), headers=headers
    ).json()

    # Soft delete retorna 204
    r_del = client.delete(f"/ocorrencias/{criado['id']}", headers=headers)
    assert r_del.status_code == 204

    # Não deve mais constar na busca ativa (404)
    r_get = client.get(f"/ocorrencias/{criado['id']}", headers=headers)
    assert r_get.status_code == 404
