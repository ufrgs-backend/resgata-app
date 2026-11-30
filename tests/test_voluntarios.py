"""Testes da rota /voluntarios: cadastro e gestão de disponibilidade."""


def _payload_disponibilidade(usuario_id, **extra):
    base = {
        "usuario_id": usuario_id,
        "tipo_ajuda": "Transporte",
        "regiao_atuacao": "Zona Sul",
    }
    base.update(extra)
    return base


def test_cadastrar_disponibilidade(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")

    resposta = client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"]))

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["tipo_ajuda"] == "Transporte"
    assert corpo["status_disponibilidade"] == "disponivel"


def test_cadastrar_disponibilidade_com_usuario_nao_voluntario_retorna_400(client, criar_usuario):
    usuario_comum = criar_usuario(tipo_perfil="comum")

    resposta = client.post("/voluntarios", json=_payload_disponibilidade(usuario_comum["id"]))

    assert resposta.status_code == 400


def test_cadastrar_disponibilidade_com_usuario_inexistente_retorna_404(client):
    resposta = client.post("/voluntarios", json=_payload_disponibilidade(999))
    assert resposta.status_code == 404


def test_listar_disponibilidades_com_filtros(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"], tipo_ajuda="Transporte"))
    client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"], tipo_ajuda="Lar temporário"))

    resposta = client.get("/voluntarios", params={"tipo_ajuda": "Transporte"})

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert len(corpo) == 1
    assert corpo[0]["tipo_ajuda"] == "Transporte"


def test_obter_disponibilidade_inexistente_retorna_404(client):
    resposta = client.get("/voluntarios/999")
    assert resposta.status_code == 404


def test_atualizar_disponibilidade(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    criada = client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"])).json()

    resposta = client.patch(f"/voluntarios/{criada['id']}", json={"status_disponibilidade": "indisponivel"})

    assert resposta.status_code == 200
    assert resposta.json()["status_disponibilidade"] == "indisponivel"


def test_atualizar_disponibilidade_inexistente_retorna_404(client):
    resposta = client.patch("/voluntarios/999", json={"status_disponibilidade": "indisponivel"})
    assert resposta.status_code == 404


def test_remover_disponibilidade(client, criar_usuario):
    voluntario = criar_usuario(tipo_perfil="voluntario")
    criada = client.post("/voluntarios", json=_payload_disponibilidade(voluntario["id"])).json()

    resposta_delete = client.delete(f"/voluntarios/{criada['id']}")
    resposta_get = client.get(f"/voluntarios/{criada['id']}")

    assert resposta_delete.status_code == 204
    assert resposta_get.status_code == 404


def test_remover_disponibilidade_inexistente_retorna_404(client):
    resposta = client.delete("/voluntarios/999")
    assert resposta.status_code == 404
