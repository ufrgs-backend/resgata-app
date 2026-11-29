"""Testes de 'guarda' para as rotas ainda não implementadas (adocao, ocorrencias,
tarefas). Hoje elas só expõem um GET placeholder que devolve lista vazia.

Objetivo destes testes: travar o contrato atual, para que, quando alguém
implementar a rota de verdade, o teste quebre e force a atualização aqui -
em vez de passar em silêncio com a implementação de verdade.
"""
import pytest


@pytest.mark.parametrize("rota", ["/adocao", "/ocorrencias", "/tarefas"])
def test_rota_pendente_lista_vazia(client, rota):
    resposta = client.get(rota)

    assert resposta.status_code == 200
    assert resposta.json() == []
