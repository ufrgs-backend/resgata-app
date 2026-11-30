"""Teste do endpoint de health check."""


def test_health_retorna_ok_e_banco_conectado(client):
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok", "banco": "conectado"}
