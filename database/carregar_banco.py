"""Cria as tabelas e insere os dados de teste no banco do DATABASE_URL (.env).
Serve para Neon, Supabase ou Docker, sem precisar instalar o psql.

Uso (na raiz do projeto, com o venv ativo):
    python database/carregar_banco.py            # schema + dados de teste
    python database/carregar_banco.py --sem-seed # só as tabelas

ATENÇÃO: apaga e recria as tabelas. Use só no banco de teste.
"""
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
import os

load_dotenv()
url = os.environ.get("DATABASE_URL", "").replace("postgresql+psycopg://", "postgresql://")
if not url:
    sys.exit("Defina DATABASE_URL no arquivo .env")

pasta = Path(__file__).parent
arquivos = ["01_schema.sql"] + ([] if "--sem-seed" in sys.argv else ["02_seed.sql"])

with psycopg.connect(url, autocommit=True) as conn:
    for nome in arquivos:
        print(f"Executando {nome}...")
        conn.execute((pasta / nome).read_text(encoding="utf-8"))
    tabelas = conn.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'public' ORDER BY 1"
    ).fetchall()

print("Pronto! Tabelas no banco:", ", ".join(t[0] for t in tabelas))
