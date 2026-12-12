"""Testes da rota /campanhas: cadastro, listagem, edição e itens da campanha."""


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _payload_campanha(usuario_id, **extra):
    base = {
        "usuario_id": usuario_id,
        "titulo": "Ração para o abrigo",
        "descricao": "Campanha para comprar ração",
    }
    base.update(extra)
    return base


def test_criar_campanha_sem_token_retorna_401(client, criar_usuario):
    usuario = criar_usuario()

    resposta = client.post("/campanhas", json=_payload_campanha(usuario["id"]))

    assert resposta.status_code == 401


def test_criar_campanha(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers)

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["titulo"] == "Ração para o abrigo"
    assert corpo["status"] == "aberta"
    assert corpo["itens"] == []


def test_criar_campanha_para_outro_usuario_retorna_403(client, criar_usuario):
    usuario = criar_usuario()
    outro = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post("/campanhas", json=_payload_campanha(outro["id"]), headers=headers)

    assert resposta.status_code == 403


def test_criar_campanha_com_itens(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    payload = _payload_campanha(usuario["id"], itens=[{"nome_item": "Ração 15kg"}, {"nome_item": "Coleira"}])

    resposta = client.post("/campanhas", json=payload, headers=headers)

    assert resposta.status_code == 201
    itens = resposta.json()["itens"]
    assert len(itens) == 2
    assert {item["nome_item"] for item in itens} == {"Ração 15kg", "Coleira"}
    assert all(item["status_item"] == "em_falta" for item in itens)


def test_criar_campanha_com_titulo_curto_retorna_422(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post("/campanhas", json=_payload_campanha(usuario["id"], titulo="A"), headers=headers)

    assert resposta.status_code == 422


def test_listar_campanhas_com_filtro_de_status(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    aberta = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers).json()
    concluida = client.post(
        "/campanhas", json=_payload_campanha(usuario["id"], titulo="Campanha 2"), headers=headers
    ).json()
    client.patch(f"/campanhas/{concluida['id']}", json={"status": "concluida"}, headers=headers)

    resposta = client.get("/campanhas", params={"status": "aberta"}, headers=headers)

    assert resposta.status_code == 200
    ids = [c["id"] for c in resposta.json()]
    assert aberta["id"] in ids
    assert concluida["id"] not in ids


def test_obter_campanha_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.get("/campanhas/999", headers=headers)
    assert resposta.status_code == 404


def test_atualizar_campanha(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criada = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers).json()

    resposta = client.patch(
        f"/campanhas/{criada['id']}",
        json={"valor_arrecadado": "150.50", "status": "concluida"},
        headers=headers,
    )

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["valor_arrecadado"] == "150.50"
    assert corpo["status"] == "concluida"


def test_atualizar_campanha_de_outro_usuario_retorna_403(client, criar_usuario):
    usuario = criar_usuario()
    outro = criar_usuario()
    headers_dono = _auth_headers(client, usuario["email"])
    headers_outro = _auth_headers(client, outro["email"])
    criada = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers_dono).json()

    resposta = client.patch(
        f"/campanhas/{criada['id']}", json={"status": "concluida"}, headers=headers_outro
    )

    assert resposta.status_code == 403


def test_atualizar_campanha_com_transicao_invalida_retorna_409(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criada = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers).json()
    client.patch(f"/campanhas/{criada['id']}", json={"status": "concluida"}, headers=headers)

    resposta = client.patch(f"/campanhas/{criada['id']}", json={"status": "aberta"}, headers=headers)

    assert resposta.status_code == 409


def test_atualizar_campanha_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.patch("/campanhas/999", json={"status": "concluida"}, headers=headers)
    assert resposta.status_code == 404


def test_adicionar_item(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criada = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers).json()

    resposta = client.post(
        f"/campanhas/{criada['id']}/itens", json={"nome_item": "Cobertor"}, headers=headers
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["nome_item"] == "Cobertor"
    assert corpo["campanha_id"] == criada["id"]
    assert corpo["status_item"] == "em_falta"


def test_adicionar_item_em_campanha_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post("/campanhas/999/itens", json={"nome_item": "Cobertor"}, headers=headers)
    assert resposta.status_code == 404


def test_adicionar_item_em_campanha_de_outro_usuario_retorna_403(client, criar_usuario):
    usuario = criar_usuario()
    outro = criar_usuario()
    headers_dono = _auth_headers(client, usuario["email"])
    headers_outro = _auth_headers(client, outro["email"])
    criada = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers_dono).json()

    resposta = client.post(
        f"/campanhas/{criada['id']}/itens", json={"nome_item": "Cobertor"}, headers=headers_outro
    )

    assert resposta.status_code == 403


def test_atualizar_item(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criada = client.post(
        "/campanhas", json=_payload_campanha(usuario["id"], itens=[{"nome_item": "Ração 15kg"}]), headers=headers
    ).json()
    item_id = criada["itens"][0]["id"]

    resposta = client.patch(
        f"/campanhas/{criada['id']}/itens/{item_id}", json={"status_item": "atendido"}, headers=headers
    )

    assert resposta.status_code == 200
    assert resposta.json()["status_item"] == "atendido"


def test_atualizar_item_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criada = client.post("/campanhas", json=_payload_campanha(usuario["id"]), headers=headers).json()

    resposta = client.patch(
        f"/campanhas/{criada['id']}/itens/999", json={"status_item": "atendido"}, headers=headers
    )

    assert resposta.status_code == 404


def test_atualizar_item_de_outra_campanha_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    campanha_1 = client.post(
        "/campanhas", json=_payload_campanha(usuario["id"], itens=[{"nome_item": "Item 1"}]), headers=headers
    ).json()
    campanha_2 = client.post(
        "/campanhas", json=_payload_campanha(usuario["id"], titulo="Campanha 2"), headers=headers
    ).json()
    item_da_campanha_1 = campanha_1["itens"][0]["id"]

    resposta = client.patch(
        f"/campanhas/{campanha_2['id']}/itens/{item_da_campanha_1}",
        json={"status_item": "atendido"},
        headers=headers,
    )

    assert resposta.status_code == 404
