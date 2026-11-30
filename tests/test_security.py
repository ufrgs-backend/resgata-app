"""Testes unitários de app.core.security (hash e verificação de senha).

Não usam o client/banco - testam só as funções puras de hashing.
"""
from app.core.security import gerar_hash_senha, verificar_senha


def test_gerar_hash_senha_tem_o_formato_esperado():
    hash_gerado = gerar_hash_senha("minhasenha123")

    partes = hash_gerado.split("$")
    assert len(partes) == 4
    assert partes[0] == "pbkdf2_sha256"


def test_gerar_hash_senha_mesmo_valor_gera_hashes_diferentes():
    # Salt aleatório a cada chamada - garante que hashes não são previsíveis
    hash_1 = gerar_hash_senha("minhasenha123")
    hash_2 = gerar_hash_senha("minhasenha123")

    assert hash_1 != hash_2


def test_verificar_senha_correta_retorna_true():
    hash_gerado = gerar_hash_senha("minhasenha123")

    assert verificar_senha("minhasenha123", hash_gerado) is True


def test_verificar_senha_incorreta_retorna_false():
    hash_gerado = gerar_hash_senha("minhasenha123")

    assert verificar_senha("senhaerrada", hash_gerado) is False


def test_verificar_senha_com_hash_malformado_retorna_false():
    assert verificar_senha("qualquer", "hash-invalido-sem-formato") is False
