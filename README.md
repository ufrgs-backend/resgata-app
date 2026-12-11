# 🐾 Resgata App - Backend

> API RESTful desenvolvida com **FastAPI** e **PostgreSQL** para o projeto **Resgata App**, uma plataforma colaborativa de proteção animal: gestão de animais, ocorrências (perdido/encontrado/resgate), adoção responsável, campanhas de doação e coordenação de voluntariado.

---

## 🚀 Tecnologias Utilizadas

* **Python 3.10+**
* **FastAPI** (framework web)
* **SQLAlchemy 2.0** (ORM)
* **PostgreSQL** (via Neon.tech em produção, ou Docker local para desenvolvimento)
* **Uvicorn** (servidor ASGI)
* **Pydantic v2 / pydantic-settings** (validação de dados e configuração)
* **Pytest + httpx** (testes automatizados)

---

## 📁 Estrutura do Projeto

```text
resgata-app/
├── app/
│   ├── main.py            # Ponto de entrada da aplicação FastAPI
│   ├── core/               # Configuração, conexão com o banco e segurança (hash de senha)
│   ├── models/              # Modelos SQLAlchemy (tabelas)
│   ├── schemas/              # Schemas Pydantic (entrada/saída da API)
│   ├── routers/                # Rotas por domínio (usuarios, animais, campanhas, ...)
│   └── services/
├── database/                # Scripts SQL de schema e seed (usados pelo Docker Compose)
├── tests/                      # Testes automatizados (pytest)
├── .env                          # Variáveis de ambiente (NÃO versionado)
├── dockercompose.yml               # Postgres local para desenvolvimento
├── requirements.txt                 # Dependências do projeto
└── pyproject.toml                    # Configuração do ruff (lint) e pytest
```

---

## ⚙️ Como Executar o Projeto Localmente

### 1. Clonar o repositório

```bash
git clone <url-do-repositorio>
cd resgata-app
```

### 2. Criar e ativar um ambiente virtual

* **Linux/macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

* **Windows (PowerShell):**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto com, no mínimo:

```env
DATABASE_URL=postgresql+psycopg://resgata:resgata@localhost:5432/resgata
APP_NAME=RESGATA API
SECRET_KEY=troque-por-uma-chave-secreta-aleatoria
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

`SECRET_KEY` é obrigatória (usada para assinar os tokens JWT) — a aplicação não sobe sem ela. `ALGORITHM` e `ACCESS_TOKEN_EXPIRE_MINUTES` são opcionais e já têm os valores acima como padrão.

Alternativa com banco de dados local via Docker:

```bash
docker compose -f dockercompose.yml up -d
```

Isso sobe um Postgres local na porta `5432` e já executa os scripts de `database/` (schema e seed) na primeira inicialização.

### 5. Iniciar o servidor

```bash
uvicorn app.main:app --reload
```

A aplicação estará disponível em `http://127.0.0.1:8000`.

---

## 📄 Documentação da API (Swagger / ReDoc)

Com o servidor rodando:

* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## ✅ Testes Automatizados

O projeto usa **pytest** com um banco **SQLite em memória** (não toca no Postgres real/`.env`), então os testes podem ser executados livremente, quantas vezes quiser, sem efeitos colaterais.

### Instalar dependências de teste

Já incluídas em `requirements.txt` (`pytest` e `httpx`). Se ainda não instalou:

```bash
pip install -r requirements.txt
```

### Rodar toda a suíte

```bash
python -m pytest tests/
```

Com mais detalhes (nome de cada teste e resultado):

```bash
python -m pytest tests/ -v
```

### Rodar testes específicos

```bash
# Só um arquivo
python -m pytest tests/test_animais.py -v

# Só os testes cujo nome contém um trecho
python -m pytest tests/ -k "foto"

# Parar no primeiro teste que falhar
python -m pytest tests/ -x
```

### Cobertura atual

| Arquivo | O que testa |
|---|---|
| `tests/test_usuarios.py` | CRUD de usuários, e-mail duplicado, validação de senha |
| `tests/test_animais.py` | Autenticação, CRUD de animais, validação de espécie/fotos, gestão de fotos (adicionar/substituir/remover) |
| `tests/test_ocorrencias.py` | Autenticação, titularidade, filtro "meus casos", máquina de estados, busca por raio e soft delete |
| `tests/test_tarefas.py` | Vínculo obrigatório (ocorrência e/ou animal), titularidade, filtros, atualização e remoção |
| `tests/test_adocao.py` | Autenticação, perfil `ong`, titularidade, máquina de estados e soft delete dos anúncios |
| `tests/test_campanhas.py` | CRUD de campanhas de doação, itens da campanha, titularidade e máquina de estados |
| `tests/test_voluntarios.py` | CRUD de disponibilidade de voluntários, perfil `voluntario` e titularidade |
| `tests/test_security.py` | Hash e verificação de senha (unitário, sem banco) |
| `tests/test_health.py` | Endpoint `/health` |

A fixture `criar_usuario` (em `tests/conftest.py`) cria usuários de teste via API. Como quase todas as rotas exigem token JWT, cada arquivo de teste tem uma função local `_auth_headers(client, email, senha)` que faz login e devolve o header `Authorization: Bearer <token>` a ser enviado nas chamadas.

---

## 🎯 Próximos Passos do MVP

* [x] Autenticação via JWT
* [x] Rotas de `/ocorrencias` (perdido/encontrado/resgate)
* [x] Rotas de `/tarefas` de cuidado
* [x] Rotas de `/adocao` (anúncios de adoção)
* [ ] Modelar a entidade "participação em resgate" (quem assumiu um caso de resgate)
* [ ] Moderação de denúncias e campanhas potencialmente fraudulentas
* [ ] Pipeline de CI (ex.: GitHub Actions rodando `pytest` a cada push/PR)

> Mais detalhes técnicos, decisões de arquitetura e pendências de autorização em [DOCUMENTACAO_TECNICA.md](DOCUMENTACAO_TECNICA.md).
