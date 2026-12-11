"""Testes da rota /adocao: publicação, listagem, edição, máquina de status e titularidade."""


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _criar_animal(client, headers, usuario_id, **extra):
    payload = {
        "usuario_id": usuario_id,
        "especie": "Cachorro",
        "nome": "Rex",
        "fotos": ["http://img.com/1.jpg"],
    }
    payload.update(extra)
    resposta = client.post("/animais", json=payload, headers=headers)
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


def _payload_anuncio(animal_id, responsavel_id, **extra):
    base = {
        "animal_id": animal_id,
        "responsavel_id": responsavel_id,
        "criterios_adocao": "Precisa ter espaço e outros pets vacinados",
    }
    base.update(extra)
    return base


def test_publicar_anuncio_sem_token_retorna_401(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers_ong = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers_ong, ong["id"])

    resposta = client.post("/adocao", json=_payload_anuncio(animal["id"], ong["id"]))

    assert resposta.status_code == 401


def test_publicar_anuncio(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])

    resposta = client.post("/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers)

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["status"] == "disponivel"
    assert corpo["animal_id"] == animal["id"]


def test_publicar_anuncio_com_perfil_nao_ong_retorna_403(client, criar_usuario):
    comum = criar_usuario(tipo_perfil="comum")
    headers = _auth_headers(client, comum["email"])
    animal = _criar_animal(client, headers, comum["id"])

    resposta = client.post("/adocao", json=_payload_anuncio(animal["id"], comum["id"]), headers=headers)

    assert resposta.status_code == 403


def test_publicar_anuncio_para_outro_responsavel_retorna_403(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    outra_ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])

    resposta = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], outra_ong["id"]), headers=headers
    )

    assert resposta.status_code == 403


def test_listar_esconde_anuncios_cancelados(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers
    ).json()
    client.delete(f"/adocao/{anuncio['id']}", headers=headers)

    resposta = client.get("/adocao", headers=headers)

    assert resposta.status_code == 200
    ids = [a["id"] for a in resposta.json()]
    assert anuncio["id"] not in ids


def test_obter_anuncio_com_detalhe_do_animal(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers
    ).json()

    resposta = client.get(f"/adocao/{anuncio['id']}", headers=headers)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["animal"]["id"] == animal["id"]
    assert len(corpo["animal"]["fotos"]) == 1


def test_obter_anuncio_inexistente_retorna_404(client, criar_usuario):
    usuario = criar_usuario()
    headers = _auth_headers(client, usuario["email"])

    resposta = client.get("/adocao/999", headers=headers)
    assert resposta.status_code == 404


def test_atualizar_anuncio(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers
    ).json()

    resposta = client.patch(
        f"/adocao/{anuncio['id']}", json={"criterios_adocao": "Só com tela nas janelas"}, headers=headers
    )

    assert resposta.status_code == 200
    assert resposta.json()["criterios_adocao"] == "Só com tela nas janelas"


def test_atualizar_anuncio_por_outra_ong_e_permitido_como_moderacao(client, criar_usuario):
    """Qualquer 'ong' pode agir como moderadora sobre anúncios de outras ongs
    (mesmo padrão adotado em /ocorrencias)."""
    ong = criar_usuario(tipo_perfil="ong")
    outra_ong = criar_usuario(tipo_perfil="ong")
    headers_dono = _auth_headers(client, ong["email"])
    headers_outra = _auth_headers(client, outra_ong["email"])
    animal = _criar_animal(client, headers_dono, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers_dono
    ).json()

    resposta = client.patch(
        f"/adocao/{anuncio['id']}", json={"criterios_adocao": "Ajuste da moderação"}, headers=headers_outra
    )

    assert resposta.status_code == 200


def test_atualizar_anuncio_por_usuario_comum_retorna_403(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    comum = criar_usuario(tipo_perfil="comum")
    headers_dono = _auth_headers(client, ong["email"])
    headers_comum = _auth_headers(client, comum["email"])
    animal = _criar_animal(client, headers_dono, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers_dono
    ).json()

    resposta = client.patch(
        f"/adocao/{anuncio['id']}", json={"criterios_adocao": "Tentativa indevida"}, headers=headers_comum
    )

    assert resposta.status_code == 403


def test_atualizar_anuncio_inexistente_retorna_404(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])

    resposta = client.patch("/adocao/999", json={"criterios_adocao": "x"}, headers=headers)
    assert resposta.status_code == 404


def test_transicao_de_status_disponivel_para_adotado(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers
    ).json()

    resposta = client.patch(
        f"/adocao/{anuncio['id']}/status", json={"status": "adotado"}, headers=headers
    )

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "adotado"


def test_transicao_de_status_invalida_retorna_409(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers
    ).json()
    client.patch(f"/adocao/{anuncio['id']}/status", json={"status": "adotado"}, headers=headers)

    resposta = client.patch(
        f"/adocao/{anuncio['id']}/status", json={"status": "disponivel"}, headers=headers
    )

    assert resposta.status_code == 409


def test_atualizar_status_por_usuario_comum_retorna_403(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    comum = criar_usuario(tipo_perfil="comum")
    headers_dono = _auth_headers(client, ong["email"])
    headers_comum = _auth_headers(client, comum["email"])
    animal = _criar_animal(client, headers_dono, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers_dono
    ).json()

    resposta = client.patch(
        f"/adocao/{anuncio['id']}/status", json={"status": "adotado"}, headers=headers_comum
    )

    assert resposta.status_code == 403


def test_remover_anuncio_soft_delete(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])
    animal = _criar_animal(client, headers, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers
    ).json()

    resposta_delete = client.delete(f"/adocao/{anuncio['id']}", headers=headers)
    resposta_get = client.get(f"/adocao/{anuncio['id']}", headers=headers)

    assert resposta_delete.status_code == 204
    assert resposta_get.status_code == 404


def test_remover_anuncio_por_usuario_comum_retorna_403(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    comum = criar_usuario(tipo_perfil="comum")
    headers_dono = _auth_headers(client, ong["email"])
    headers_comum = _auth_headers(client, comum["email"])
    animal = _criar_animal(client, headers_dono, ong["id"])
    anuncio = client.post(
        "/adocao", json=_payload_anuncio(animal["id"], ong["id"]), headers=headers_dono
    ).json()

    resposta = client.delete(f"/adocao/{anuncio['id']}", headers=headers_comum)

    assert resposta.status_code == 403


def test_remover_anuncio_inexistente_retorna_404(client, criar_usuario):
    ong = criar_usuario(tipo_perfil="ong")
    headers = _auth_headers(client, ong["email"])

    resposta = client.delete("/adocao/999", headers=headers)
    assert resposta.status_code == 404
