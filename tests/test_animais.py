"""Testes da rota /animais: autenticacao, cadastro, listagem, edicao e gestao de fotos."""


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _payload_animal(usuario_id, **extra):
    base = {
        "usuario_id": usuario_id,
        "especie": "Cachorro",
        "nome": "Rex",
        "fotos": ["http://img.com/1.jpg"],
    }
    base.update(extra)
    return base


def test_criar_animal_sem_token_retorna_401(client):
    resposta = client.post("/animais", json=_payload_animal(1))
    assert resposta.status_code == 401


def test_criar_animal(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["nome"] == "Rex"
    assert corpo["usuario_id"] == usuario["id"]
    assert len(corpo["fotos"]) == 1
    assert corpo["fotos"][0]["foto_url"] == "http://img.com/1.jpg"


def test_criar_animal_para_outro_usuario_retorna_403(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post("/animais", json=_payload_animal(999), headers=headers)
    assert resposta.status_code == 403


def test_criar_animal_sem_fotos_retorna_422(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post(
        "/animais", json=_payload_animal(usuario["id"], fotos=[]), headers=headers
    )

    assert resposta.status_code == 422


def test_criar_animal_com_mais_de_dez_fotos_retorna_422(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    fotos = [f"http://img.com/{i}.jpg" for i in range(11)]

    resposta = client.post(
        "/animais", json=_payload_animal(usuario["id"], fotos=fotos), headers=headers
    )

    assert resposta.status_code == 422


def test_criar_animal_com_especie_invalida_retorna_422(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post(
        "/animais",
        json=_payload_animal(usuario["id"], especie="Dinossauro"),
        headers=headers,
    )

    assert resposta.status_code == 422


def test_listar_animais_com_filtro_de_especie(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    client.post(
        "/animais",
        json=_payload_animal(usuario["id"], especie="Cachorro"),
        headers=headers,
    )
    client.post(
        "/animais",
        json=_payload_animal(usuario["id"], especie="Gato", nome="Mimi"),
        headers=headers,
    )

    resposta = client.get("/animais", params={"especie": "Gato"}, headers=headers)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert len(corpo) == 1
    assert corpo[0]["nome"] == "Mimi"


def test_obter_animal_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.get("/animais/999", headers=headers)
    assert resposta.status_code == 404


def test_atualizar_animal(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()

    resposta = client.patch(
        f"/animais/{criado['id']}",
        json={"nome": "Rex Atualizado", "vacinado": True},
        headers=headers,
    )

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["nome"] == "Rex Atualizado"
    assert corpo["vacinado"] is True


def test_atualizar_animal_substitui_galeria_de_fotos(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()

    resposta = client.patch(
        f"/animais/{criado['id']}",
        json={"fotos": ["http://img.com/nova1.jpg", "http://img.com/nova2.jpg"]},
        headers=headers,
    )

    assert resposta.status_code == 200
    urls = [f["foto_url"] for f in resposta.json()["fotos"]]
    assert urls == ["http://img.com/nova1.jpg", "http://img.com/nova2.jpg"]


def test_atualizar_animal_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.patch(
        "/animais/999", json={"nome": "Não existe"}, headers=headers
    )
    assert resposta.status_code == 404


def test_adicionar_foto(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()

    resposta = client.post(
        f"/animais/{criado['id']}/fotos",
        json={"foto_url": "http://img.com/2.jpg"},
        headers=headers,
    )

    assert resposta.status_code == 201
    assert resposta.json()["foto_url"] == "http://img.com/2.jpg"


def test_adicionar_foto_em_animal_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.post(
        "/animais/999/fotos",
        json={"foto_url": "http://img.com/2.jpg"},
        headers=headers,
    )
    assert resposta.status_code == 404


def test_adicionar_foto_acima_do_limite_retorna_400(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais",
        json=_payload_animal(
            usuario["id"], fotos=[f"http://img.com/{i}.jpg" for i in range(10)]
        ),
        headers=headers,
    ).json()
    assert len(criado["fotos"]) == 10

    resposta = client.post(
        f"/animais/{criado['id']}/fotos",
        json={"foto_url": "http://img.com/11.jpg"},
        headers=headers,
    )

    assert resposta.status_code == 400


def test_substituir_foto(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()
    foto_id = criado["fotos"][0]["id"]

    resposta = client.patch(
        f"/animais/{criado['id']}/fotos/{foto_id}",
        json={"foto_url": "http://img.com/substituida.jpg"},
        headers=headers,
    )

    assert resposta.status_code == 200
    assert resposta.json()["foto_url"] == "http://img.com/substituida.jpg"


def test_substituir_foto_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()

    resposta = client.patch(
        f"/animais/{criado['id']}/fotos/999",
        json={"foto_url": "http://img.com/x.jpg"},
        headers=headers,
    )

    assert resposta.status_code == 404


def test_substituir_foto_de_outro_animal_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    animal_1 = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()
    animal_2 = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()
    foto_do_animal_1 = animal_1["fotos"][0]["id"]

    resposta = client.patch(
        f"/animais/{animal_2['id']}/fotos/{foto_do_animal_1}",
        json={"foto_url": "http://img.com/x.jpg"},
        headers=headers,
    )

    assert resposta.status_code == 404


def test_remover_foto(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais",
        json=_payload_animal(
            usuario["id"], fotos=["http://img.com/1.jpg", "http://img.com/2.jpg"]
        ),
        headers=headers,
    ).json()
    foto_id = criado["fotos"][0]["id"]

    resposta = client.delete(
        f"/animais/{criado['id']}/fotos/{foto_id}", headers=headers
    )

    assert resposta.status_code == 204


def test_remover_ultima_foto_retorna_400(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()
    foto_id = criado["fotos"][0]["id"]

    resposta = client.delete(
        f"/animais/{criado['id']}/fotos/{foto_id}", headers=headers
    )

    assert resposta.status_code == 400


def test_remover_foto_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])
    criado = client.post(
        "/animais", json=_payload_animal(usuario["id"]), headers=headers
    ).json()

    resposta = client.delete(f"/animais/{criado['id']}/fotos/999", headers=headers)

    assert resposta.status_code == 404
