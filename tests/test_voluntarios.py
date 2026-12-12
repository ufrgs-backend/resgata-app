"""Testes da rota /voluntarios: cadastro e gestão de disponibilidade."""


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _payload_disponibilidade(usuario_id, **extra):
    base = {
        "usuario_id": usuario_id,
        "tipo_ajuda": "Transporte",
        "regiao_atuacao": "Zona Sul",
    }
    base.update(extra)
    return base


def test_cadastrar_disponibilidade_sem_token_retorna_401(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")

    resposta = client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"]))

    assert resposta.status_code == 401


def test_cadastrar_disponibilidade(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    headers = _auth_headers(client, voluntario["email"])

    resposta = client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"]), headers=headers)

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["tipo_ajuda"] == "Transporte"
    assert corpo["status_disponibilidade"] == "disponivel"


def test_cadastrar_disponibilidade_com_perfil_nao_voluntario_retorna_403(client, criar_usuario):
    usuario_comum = criar_usuario(tipo_perfil="comum")
    headers = _auth_headers(client, usuario_comum["email"])

    resposta = client.post("/voluntarios", json=_payload_disponibilidade(usuario_comum["id"]), headers=headers)

    assert resposta.status_code == 403


def test_cadastrar_disponibilidade_para_outro_usuario_retorna_403(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    outro_voluntario = criar_usuario(tipo_perfil="voluntario")
    headers = _auth_headers(client, voluntario["email"])

    resposta = client.post(
        "/voluntarios", json=_payload_disponibilidade(outro_voluntario["id"]), headers=headers
    )

    assert resposta.status_code == 403


def test_listar_disponibilidades_com_filtros(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    headers = _auth_headers(client, voluntario["email"])
    client.post(
        "/voluntarios",
        json=_payload_disponibilidade(voluntario["id"], tipo_ajuda="Transporte"),
        headers=headers,
    )
    client.post(
        "/voluntarios",
        json=_payload_disponibilidade(voluntario["id"], tipo_ajuda="Lar temporário"),
        headers=headers,
    )

    resposta = client.get("/voluntarios", params={"tipo_ajuda": "Transporte"}, headers=headers)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert len(corpo) == 1
    assert corpo[0]["tipo_ajuda"] == "Transporte"


def test_obter_disponibilidade_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.get("/voluntarios/999", headers=headers)
    assert resposta.status_code == 404


def test_atualizar_disponibilidade(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    headers = _auth_headers(client, voluntario["email"])
    criada = client.post(
        "/voluntarios", json=_payload_disponibilidade(voluntario["id"]), headers=headers
    ).json()

    resposta = client.patch(
        f"/voluntarios/{criada['id']}", json={"status_disponibilidade": "indisponivel"}, headers=headers
    )

    assert resposta.status_code == 200
    assert resposta.json()["status_disponibilidade"] == "indisponivel"


def test_atualizar_disponibilidade_de_outro_usuario_retorna_403(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    outro = criar_usuario(tipo_perfil="voluntario")
    headers_dono = _auth_headers(client, voluntario["email"])
    headers_outro = _auth_headers(client, outro["email"])
    criada = client.post(
        "/voluntarios", json=_payload_disponibilidade(voluntario["id"]), headers=headers_dono
    ).json()

    resposta = client.patch(
        f"/voluntarios/{criada['id']}", json={"status_disponibilidade": "indisponivel"}, headers=headers_outro
    )

    assert resposta.status_code == 403


def test_atualizar_disponibilidade_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.patch(
        "/voluntarios/999", json={"status_disponibilidade": "indisponivel"}, headers=headers
    )
    assert resposta.status_code == 404


def test_remover_disponibilidade(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    headers = _auth_headers(client, voluntario["email"])
    criada = client.post(
        "/voluntarios", json=_payload_disponibilidade(voluntario["id"]), headers=headers
    ).json()

    resposta_delete = client.delete(f"/voluntarios/{criada['id']}", headers=headers)
    resposta_get = client.get(f"/voluntarios/{criada['id']}", headers=headers)

    assert resposta_delete.status_code == 204
    assert resposta_get.status_code == 404


def test_remover_disponibilidade_de_outro_usuario_retorna_403(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    outro = criar_usuario(tipo_perfil="voluntario")
    headers_dono = _auth_headers(client, voluntario["email"])
    headers_outro = _auth_headers(client, outro["email"])
    criada = client.post(
        "/voluntarios", json=_payload_disponibilidade(voluntario["id"]), headers=headers_dono
    ).json()

    resposta = client.delete(f"/voluntarios/{criada['id']}", headers=headers_outro)

    assert resposta.status_code == 403


def test_remover_disponibilidade_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.delete("/voluntarios/999", headers=headers)
    assert resposta.status_code == 404
