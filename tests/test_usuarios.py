"""Testes da rota /usuarios.

Convenção do pytest: arquivos começam com test_, funções começam com test_.
Cada teste recebe `client` (ver tests/conftest.py) e faz requisições HTTP
de verdade contra a API, como se fosse o Postman - só que automatizado.
"""


def _auth_headers(client, email, senha="senha123"):
    res = client.post("/auth/login", data={"username": email, "password": senha})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_criar_usuario(client):
    resposta = client.post("/usuarios", json={
        "nome": "Maria Teste",
        "email": "maria@teste.com",
        "senha": "senha123",
    })

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["email"] == "maria@teste.com"
    assert corpo["tipo_perfil"] == "comum"  # valor default do schema
    assert "senha" not in corpo
    assert "senha_hash" not in corpo  # nunca pode vazar o hash


def test_criar_usuario_com_email_duplicado_retorna_409(client):
    payload = {"nome": "Maria", "email": "duplicado@teste.com", "senha": "senha123"}

    client.post("/usuarios", json=payload)
    resposta_duplicada = client.post("/usuarios", json=payload)

    assert resposta_duplicada.status_code == 409


def test_criar_usuario_com_senha_curta_retorna_422(client):
    resposta = client.post("/usuarios", json={
        "nome": "Maria",
        "email": "maria2@teste.com",
        "senha": "123",  # schema exige min_length=6
    })

    assert resposta.status_code == 422


def test_listar_usuarios_sem_token_retorna_401(client):
    resposta = client.get("/usuarios")
    assert resposta.status_code == 401


def test_obter_usuario_inexistente_retorna_404(client):
    criado = client.post("/usuarios", json={
        "nome": "Autenticado", "email": "autenticado@teste.com", "senha": "senha123",
    }).json()
    headers = _auth_headers(client, criado["email"])

    resposta = client.get("/usuarios/999", headers=headers)
    assert resposta.status_code == 404


def test_listar_usuarios(client):
    r1 = client.post("/usuarios", json={"nome": "Usuario A", "email": "a@teste.com", "senha": "senha123"})
    r2 = client.post("/usuarios", json={"nome": "Usuario B", "email": "b@teste.com", "senha": "senha123"})
    assert r1.status_code == 201
    assert r2.status_code == 201
    headers = _auth_headers(client, "a@teste.com")

    resposta = client.get("/usuarios", headers=headers)

    assert resposta.status_code == 200
    assert len(resposta.json()) == 2


def test_atualizar_usuario(client):
    criado = client.post("/usuarios", json={
        "nome": "Nome Antigo", "email": "update@teste.com", "senha": "senha123",
    }).json()
    headers = _auth_headers(client, criado["email"])

    resposta = client.patch(f"/usuarios/{criado['id']}", json={"nome": "Nome Novo"}, headers=headers)

    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Nome Novo"


def test_deletar_usuario(client):
    criado = client.post("/usuarios", json={
        "nome": "Para Deletar", "email": "deletar@teste.com", "senha": "senha123",
    }).json()
    observador = client.post("/usuarios", json={
        "nome": "Observador", "email": "observador@teste.com", "senha": "senha123",
    }).json()
    headers = _auth_headers(client, criado["email"])
    headers_observador = _auth_headers(client, observador["email"])

    resposta_delete = client.delete(f"/usuarios/{criado['id']}", headers=headers)
    # Usa o token de outro usuário para consultar: o token de quem acabou de ser
    # deletado deixa de ser válido (get_current_user não encontra mais o usuário).
    resposta_get = client.get(f"/usuarios/{criado['id']}", headers=headers_observador)

    assert resposta_delete.status_code == 204
    assert resposta_get.status_code == 404
