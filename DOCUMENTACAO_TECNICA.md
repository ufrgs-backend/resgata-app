# 🐾 Resgata App — Documentação Técnica Completa

> Material de apoio para estudo e apresentação do projeto. Explica **o que** foi construído, **com o quê**, e **por quê**, incluindo os conceitos técnicos por trás de cada escolha.

---

## 1. O que é o projeto

O **Resgata App** é o **backend (API)** de uma plataforma colaborativa de proteção animal. Ele não tem interface visual (tela) — é uma API RESTful que um futuro app mobile/web vai consumir. As funcionalidades que ela sustenta são:

- Cadastro de **animais** (com fotos) por quem os resgatou ou cuida deles;
- **Ocorrências** de animais perdidos, encontrados ou que precisam de resgate;
- **Anúncios de adoção** responsável;
- **Campanhas de doação** (dinheiro e itens físicos, como ração e remédios);
- **Voluntariado**: pessoas que se cadastram como disponíveis para ajudar (transporte, lar temporário etc.);
- **Tarefas de cuidado** vinculadas a ocorrências/animais (ex.: "levar ao veterinário").

É um projeto em grupo: o código organiza o trabalho em "Pessoa A" (animais, ocorrências e tarefas) e "Pessoa B" (adoção, campanhas, voluntariado). Todos os módulos do MVP já estão implementados — **usuários, autenticação, animais, ocorrências, tarefas, adoção, campanhas e voluntariado** — restando principalmente consolidar testes e fechar lacunas de autorização (ver seção 11).

---

## 2. Stack tecnológica — o que é cada peça e por que ela está aqui

| Tecnologia | Papel no projeto | Por que essa escolha |
|---|---|---|
| **Python 3.10+** | Linguagem da aplicação | Sintaxe simples, ótimo suporte a tipagem (`int \| None`), ecossistema maduro para APIs |
| **FastAPI** | Framework web (recebe requisições HTTP e devolve respostas) | Gera documentação automática (Swagger), valida dados automaticamente com Pydantic, é assíncrono e muito usado no mercado |
| **Uvicorn** | Servidor ASGI | É o programa que efetivamente "liga" a aplicação e escuta a porta de rede; o FastAPI é só o código, o Uvicorn é quem roda esse código como servidor |
| **SQLAlchemy 2.0** | ORM (Object-Relational Mapper) | Permite escrever Python (`select(Animal).where(...)`) em vez de SQL puro; abstrai Postgres/SQLite, facilita testes |
| **PostgreSQL** | Banco de dados relacional | Banco robusto, gratuito, com suporte a tipos avançados (numeric, timestamp); hospedado via **Neon.tech** em produção (serverless Postgres) |
| **psycopg (v3)** | Driver de conexão Python ↔ PostgreSQL | É o "tradutor" que permite o SQLAlchemy falar com o Postgres |
| **Pydantic v2 / pydantic-settings** | Validação de dados e configuração | Valida o formato de cada campo recebido (e-mail, tamanho de string, enum) antes de chegar no banco; `pydantic-settings` lê o `.env` |
| **PyJWT** | Geração/validação de tokens JWT | Implementa a autenticação sem precisar guardar sessão no servidor |
| **python-multipart** | Suporte a formulários (`multipart/form-data`) | Necessário para o FastAPI aceitar o formulário de login OAuth2 (`username`/`password`) |
| **python-dotenv** | Carrega variáveis do `.env` | Usado pelo script de carga do banco (fora do ciclo do FastAPI) |
| **Docker / docker compose** | Ambiente de banco local | Sobe um Postgres 16 containerizado para desenvolvimento sem precisar instalar Postgres na máquina |
| **Pytest + httpx** | Testes automatizados | `TestClient` do FastAPI usa `httpx` por baixo dos panos para simular requisições HTTP sem precisar de servidor rodando |
| **SQLite em memória** | Banco usado **só** nos testes | Testes rápidos e isolados, não tocam no Postgres real |
| **Ruff** (`pyproject.toml`) | Linter | Garante padronização do código (ex.: trata `Depends()` como "imutável" para não disparar falso positivo de bug) |

---

## 3. Arquitetura do projeto

O projeto segue uma arquitetura em camadas, típica de APIs FastAPI "em escala de produção":

```
Requisição HTTP
      │
      ▼
┌─────────────┐   define a URL, método HTTP e dependências (auth, db)
│   Router    │   app/routers/*.py
└─────────────┘
      │ recebe o schema já validado pelo Pydantic
      ▼
┌─────────────┐   valida o formato dos dados de entrada/saída
│   Schema    │   app/schemas/*.py  (Pydantic BaseModel)
└─────────────┘
      │
      ▼
┌─────────────┐   representa a tabela do banco e os relacionamentos
│   Model     │   app/models/*.py   (SQLAlchemy ORM)
└─────────────┘
      │
      ▼
┌─────────────┐
│ PostgreSQL  │
└─────────────┘
```

Camadas de apoio (`app/core/`):

- **`config.py`** — lê variáveis de ambiente (`DATABASE_URL`, `SECRET_KEY`, etc.) via `pydantic-settings`;
- **`database.py`** — cria o `engine` do SQLAlchemy, a `SessionLocal` (fábrica de sessões) e a dependência `get_db()`, que abre uma conexão por requisição e garante que ela seja fechada ao final;
- **`security.py`** — hashing de senha (PBKDF2) e criação/decodificação de JWT;
- **`auth.py`** — dependências reutilizáveis de autenticação/autorização (`get_current_user`, `exigir_perfis(...)`).

### Injeção de dependências (`Depends`)

É o padrão mais importante do FastAPI usado no projeto. Em vez de cada rota abrir sua própria conexão com o banco ou validar o token manualmente, ela **declara o que precisa** como parâmetro:

```python
def criar_usuario(dados: UsuarioCreate, db: Session = Depends(get_db)):
```

O FastAPI resolve `Depends(get_db)` automaticamente antes de chamar a função. Isso é usado para:
- `Depends(get_db)` → abrir/fechar a sessão do banco;
- `Depends(get_current_user)` → exigir token JWT válido;
- `Depends(exigir_perfis("ong"))` → exigir token válido **e** que o usuário tenha um `tipo_perfil` específico.

---

## 4. Modelagem do banco de dados

Banco relacional com 9 tabelas, definidas em [database/01_schema.sql](database/01_schema.sql) e espelhadas nas classes de [app/models/](app/models/).

### Diagrama de relacionamentos

```
usuarios ──┬──< animais ──┬──< fotos_animais
           │               ├──< ocorrencias (opcional)
           │               ├──< anuncios_adocao
           │               └──< tarefas (opcional)
           │
           ├──< ocorrencias
           ├──< campanhas_doacao ──< itens_campanha
           ├──< disponibilidade_voluntarios
           ├──< anuncios_adocao (como responsavel, perfil "ong")
           └──< tarefas (como responsavel)
```

`──<` = relação "um para muitos" (1 usuário pode ter N animais, N ocorrências, etc.)

### Tabelas e campos principais

| Tabela | Campos-chave | Observações |
|---|---|---|
| **usuarios** | `id`, `nome`, `email` (único), `senha_hash`, `tipo_perfil`, `telefone`, `foto_url` | `tipo_perfil`: `comum`, `voluntario` ou `ong`. É a tabela central — tudo referencia um usuário |
| **animais** | `id`, `nome` (nulo se resgate desconhecido), `especie`, `raca`, `genero`, `porte`, `idade_aprox`, `vacinado`, `castrado`, `descricao`, `usuario_id` | `especie`: Cachorro/Gato/Outros · `genero`: Macho/Femea · `porte`: pequeno/medio/grande |
| **fotos_animais** | `id`, `animal_id`, `foto_url` | Relação 1:N com `animais`; regra de negócio: mínimo 1, máximo 10 fotos |
| **ocorrencias** | `id`, `usuario_id`, `animal_id` (opcional), `tipo`, `status`, `localizacao_texto`, `latitude`, `longitude` | `tipo`: perdido/encontrado/resgate · `status`: pendente → em_atendimento → concluido |
| **anuncios_adocao** | `id`, `animal_id`, `responsavel_id`, `status`, `criterios_adocao` | `status`: disponivel/adotado/cancelado. Só uma "ong" pode publicar |
| **campanhas_doacao** | `id`, `usuario_id`, `titulo`, `descricao`, `meta_arrecadacao`, `valor_arrecadado`, `status`, `prazo` | Valores monetários em `NUMERIC(10,2)` (evita erro de ponto flutuante) |
| **itens_campanha** | `id`, `campanha_id`, `nome_item`, `status_item` | `status_item`: em_falta/atendido — itens físicos necessários na campanha |
| **disponibilidade_voluntarios** | `id`, `usuario_id`, `tipo_ajuda`, `regiao_atuacao`, `status_disponibilidade` | Só usuários do tipo `voluntario` podem cadastrar |
| **tarefas** | `id`, `ocorrencia_id`, `animal_id`, `responsavel_id`, `titulo`, `descricao`, `prioridade`, `status`, `prazo` | `prioridade`: baixa/media/alta · todas as FKs são opcionais (a tarefa pode estar ligada a uma ocorrência e/ou a um animal) |

### Decisões técnicas no schema SQL

- `GENERATED BY DEFAULT AS IDENTITY` → equivalente moderno do `SERIAL`, gera os IDs automaticamente;
- Chaves estrangeiras `DEFERRABLE INITIALLY IMMEDIATE` → permite, se necessário, inserir registros relacionados dentro de uma mesma transação antes de validar a FK;
- `COMMENT ON COLUMN` → documenta no próprio banco quais são os valores válidos de cada campo "tipo enum" (o Postgres não tem enum nativo sendo usado aqui; a validação de verdade acontece na camada Pydantic, com `Literal[...]`);
- Índices (`idx_ocorrencias_tipo_status`, `idx_ocorrencias_lat_lng`, `idx_anuncios_status`, `idx_tarefas_status`) → otimizam os filtros mais comuns da API (listagens por status/tipo/localização).

### Scripts de banco (`database/`)

- `01_schema.sql` — cria as tabelas do zero (`DROP TABLE ... CASCADE` antes de recriar);
- `02_seed.sql` — dados de exemplo para desenvolvimento;
- `carregar_banco.py` — script Python que lê `DATABASE_URL` do `.env` e executa os dois arquivos via `psycopg`, sem precisar do `psql` instalado; funciona tanto com o Docker local quanto com Neon/Supabase em produção.

---

## 5. Autenticação e autorização

### Fluxo de login (JWT)

1. Cliente envia `POST /auth/login` com `username` (e-mail) e `password` em formato `multipart/form-data` — padrão exigido pelo `OAuth2PasswordRequestForm` do FastAPI;
2. O servidor busca o usuário pelo e-mail e confere a senha com `verificar_senha()`;
3. Se válido, gera um **JWT** com `criar_access_token({"sub": usuario.id, "tipo_perfil": ...})`, válido por `ACCESS_TOKEN_EXPIRE_MINUTES` (padrão 60 min);
4. O cliente recebe `{ "access_token": "...", "token_type": "bearer" }` e deve enviá-lo em requisições futuras no header `Authorization: Bearer <token>`.

### Por que JWT (e não sessão em banco)?

JWT é **stateless**: o próprio token contém a informação necessária (`sub` = id do usuário) assinada digitalmente com `SECRET_KEY`. O servidor não precisa guardar nada — só valida a assinatura e a expiração a cada requisição. Isso facilita escalar a API horizontalmente (múltiplas instâncias não precisam compartilhar estado de sessão).

### Hash de senha (PBKDF2-SHA256)

Implementado "na mão" em [app/core/security.py](app/core/security.py), usando só a biblioteca padrão do Python (`hashlib`, `hmac`, `secrets`) — sem depender de `passlib`/`bcrypt`:

- Gera um **salt** aleatório de 16 bytes por senha (`secrets.token_bytes`);
- Aplica **390.000 iterações** de PBKDF2-HMAC-SHA256 (número alto de iterações = mais lento para um atacante tentar "forçar" a senha por brute-force);
- Salva no banco como string: `pbkdf2_sha256$390000$<salt_hex>$<hash_hex>`;
- Na verificação, usa `hmac.compare_digest()` (comparação em tempo constante) para evitar *timing attacks*.

### Autorização por perfil (`tipo_perfil`)

Além de "estar logado", algumas rotas exigem um perfil específico, usando a fábrica de dependência `exigir_perfis(*perfis)`:

- `POST /adocao` → só `tipo_perfil == "ong"` pode publicar um anúncio;
- `POST /voluntarios` → só `tipo_perfil == "voluntario"` pode cadastrar disponibilidade.

Além disso, o próprio corpo da requisição é validado contra o usuário logado (ex.: `usuario_id` enviado no payload precisa ser igual ao `id` de quem está autenticado) — evita que alguém cadastre um animal ou anúncio "em nome" de outro usuário.

### Autorização por titularidade (dono do registro)

O módulo `/ocorrencias` introduziu um segundo padrão de autorização, além do `exigir_perfis`: em `PATCH /ocorrencias/{id}`, `PATCH /ocorrencias/{id}/status` e `DELETE /ocorrencias/{id}`, a rota verifica se `usuario_atual.id == ocorrencia.usuario_id` (ou se o usuário é `ong`), rejeitando com `403` quem tentar alterar o chamado de outra pessoa.

Esse padrão foi **padronizado nos demais módulos** (antes só existia em `/ocorrencias`), cada um com uma função local `_verificar_titularidade(...)` no respectivo router:

- **`/campanhas`**: dono = `usuario_id` da campanha (quem criou). Vale para `PATCH`/`DELETE` da campanha e para adicionar/editar itens;
- **`/voluntarios`**: dono = `usuario_id` da disponibilidade (o próprio voluntário). Vale para `PATCH`/`DELETE`;
- **`/adocao`**: dono = `responsavel_id` do anúncio (a ong que publicou). Vale para `PATCH`, `PATCH /status` e `DELETE`;
- **`/tarefas`**: não há um único "dono" natural, então a regra é mais ampla — pode alterar quem é o `responsavel_id` da tarefa, quem é dono da ocorrência vinculada (`ocorrencia.usuario_id`) ou do animal vinculado (`animal.usuario_id`). Exceção: se a tarefa **ainda não tem responsável** (`responsavel_id is None`), qualquer usuário autenticado pode se auto-atribuir a ela (enviando `responsavel_id` igual ao seu próprio id no `PATCH`), mesmo sem nenhum vínculo prévio — é o fluxo de um voluntário "pegar" uma tarefa em aberto.

Em todos os casos, um usuário com `tipo_perfil == "ong"` pode agir como uma espécie de moderador e alterar o registro de qualquer outra pessoa — a mesma regra já usada em `/ocorrencias` (por isso uma `ong` também pode alterar o anúncio de adoção de **outra** `ong`, por exemplo).

---

## 6. Endpoints da API

> Prefixo de cada módulo = tag no Swagger (`/docs`). Rotas marcadas com 🔒 exigem `Authorization: Bearer <token>`.

### `/auth` — Autenticação
| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/login` | Troca e-mail + senha por um JWT |

### `/usuarios` — Usuários (✅ implementado — serve de modelo)
| Método | Rota | Descrição |
|---|---|---|
| POST | `/usuarios` | Cadastro público (sem login) |
| GET 🔒 | `/usuarios` | Lista com paginação (`skip`/`limit`) e filtro `tipo_perfil` |
| GET 🔒 | `/usuarios/{id}` | Detalhe de um usuário |
| PATCH 🔒 | `/usuarios/{id}` | Atualiza campos (nome, telefone, foto) |
| DELETE 🔒 | `/usuarios/{id}` | Remove o usuário |

### `/animais` — Animais e fotos (✅ implementado) — todas as rotas 🔒
| Método | Rota | Descrição |
|---|---|---|
| POST | `/animais` | Cadastra animal + fotos no mesmo envio (1 a 10 fotos). `usuario_id` precisa ser o do usuário logado |
| GET | `/animais` | Lista com filtros `especie`/`porte`/`genero` + paginação |
| GET | `/animais/{id}` | Detalhe com fotos carregadas (`selectinload`) |
| PATCH | `/animais/{id}` | Atualiza campos; se enviar `fotos`, **substitui a galeria inteira** |
| POST | `/animais/{id}/fotos` | Adiciona uma foto avulsa (máx. 10 por animal) |
| PATCH | `/animais/{id}/fotos/{foto_id}` | Troca a URL de uma foto específica |
| DELETE | `/animais/{id}/fotos/{foto_id}` | Remove uma foto (bloqueado se for a última do animal) |

### `/adocao` — Anúncios de adoção (✅ implementado) — todas 🔒
| Método | Rota | Descrição |
|---|---|---|
| POST | `/adocao` | Publica anúncio — exige perfil `ong`; `responsavel_id` deve ser o do usuário logado e também ser `ong` |
| GET | `/adocao` | Lista com filtros `status_anuncio`/`especie`/`porte`; por padrão **esconde** anúncios cancelados |
| GET | `/adocao/{id}` | Detalhe com dados do animal e fotos; esconde anúncios cancelados (`404`) |
| PATCH | `/adocao/{id}` | Atualiza campos (ex.: critérios de adoção); só a `ong` responsável (ou outra `ong`) pode alterar |
| PATCH | `/adocao/{id}/status` | Troca status respeitando a máquina de estados abaixo; mesma checagem de titularidade |
| DELETE | `/adocao/{id}` | Soft delete — marca `status = "cancelado"` em vez de apagar a linha; mesma checagem de titularidade |

**Máquina de estados** (`TRANSOES_VALIDAS_ADOCAO` em [app/routers/adocao.py](app/routers/adocao.py)): `disponivel → adotado | cancelado`, `adotado → cancelado`; `cancelado` é estado final. Transição inválida retorna `409 Conflict`.

### `/campanhas` — Campanhas de doação (✅ implementado) — todas 🔒
| Método | Rota | Descrição |
|---|---|---|
| POST | `/campanhas` | Cria campanha + lista de itens necessários; `usuario_id` precisa ser o do usuário logado |
| GET | `/campanhas` | Lista com filtro `status` + paginação |
| GET | `/campanhas/{id}` | Detalhe |
| PATCH | `/campanhas/{id}` | Atualiza campos; só quem criou a campanha (ou uma `ong`) pode alterar; valida transição de `status` |
| DELETE | `/campanhas/{id}` | Remove (hard delete); mesma checagem de titularidade |
| POST | `/campanhas/{id}/itens` | Adiciona item à campanha; mesma checagem de titularidade |
| PATCH | `/campanhas/{id}/itens/{item_id}` | Atualiza status do item (em_falta/atendido); mesma checagem de titularidade |

**Máquina de estados** (`TRANSOES_VALIDAS_CAMPANHA` em [app/routers/campanhas.py](app/routers/campanhas.py)): `aberta → concluida`; `concluida` é estado final. Transição inválida retorna `409 Conflict`.

### `/voluntarios` — Disponibilidade de voluntários (✅ implementado) — todas 🔒
| Método | Rota | Descrição |
|---|---|---|
| POST | `/voluntarios` | Cadastra disponibilidade — exige perfil `voluntario` |
| GET | `/voluntarios` | Lista com filtros `tipo_ajuda`/`regiao`/`status_disponibilidade` |
| GET | `/voluntarios/{id}` | Detalhe |
| PATCH | `/voluntarios/{id}` | Atualiza campos; só o próprio voluntário (ou uma `ong`) pode alterar |
| DELETE | `/voluntarios/{id}` | Remove; mesma checagem de titularidade |

### `/ocorrencias` — perdido/encontrado/resgate (✅ implementado) — todas 🔒
| Método | Rota | Descrição |
|---|---|---|
| POST | `/ocorrencias` | Cadastra ocorrência; `usuario_id` precisa ser o do usuário logado; se `animal_id` for informado, precisa existir |
| GET | `/ocorrencias` | Lista com filtros `tipo`/`status_filtro`/`usuario_id` (visão "Meus Casos") e busca geográfica `lat`/`lng`/`raio_km` (fórmula de Haversine); por padrão **esconde** ocorrências canceladas |
| GET | `/ocorrencias/{id}` | Detalhe com autor (`autor`, via `usuario`) e animal/fotos carregados (`selectinload`) |
| PATCH | `/ocorrencias/{id}` | Atualização parcial; só o autor do chamado (ou um usuário `ong`) pode alterar; valida `animal_id` e, se enviado, a transição de `status` |
| PATCH | `/ocorrencias/{id}/status` | Troca o status respeitando a máquina de estados abaixo |
| DELETE | `/ocorrencias/{id}` | Soft delete — marca `status = "cancelado"`; só o autor (ou `ong`) pode cancelar |

**Máquina de estados** (`TRANSOES_VALIDAS` em [app/routers/ocorrencias.py](app/routers/ocorrencias.py)): `pendente → em_atendimento | cancelado`, `em_atendimento → concluido | cancelado`; `concluido` e `cancelado` são estados finais. Transição inválida retorna `409 Conflict`.

**Busca por raio no mapa**: quando `lat`, `lng` e `raio_km` são informados, a rota primeiro filtra candidatos por uma caixa delimitadora (graus de latitude/longitude aproximados a partir do raio) e depois recalcula a distância real com a fórmula de **Haversine**, mantendo só quem está de fato dentro do raio — evita rodar a fórmula (mais cara) em todas as linhas da tabela.

**Privacidade**: toda resposta passa por `_arredondar_coordenadas`, que arredonda `latitude`/`longitude` para 3 casas decimais (≈100 m), implementando a exigência do documento de concepção de não expor a localização exata.

### `/tarefas` — tarefas de cuidado (✅ implementado) — todas 🔒
| Método | Rota | Descrição |
|---|---|---|
| POST | `/tarefas` | Cria tarefa; exige vínculo com pelo menos `ocorrencia_id` **ou** `animal_id` (`400` se nenhum for enviado); valida existência de `ocorrencia_id`/`animal_id`/`responsavel_id` |
| GET | `/tarefas` | Lista com filtros `status`/`prioridade`/`responsavel_id`/`ocorrencia_id`/`animal_id` e `atrasadas=true` (pendentes com `prazo` no passado) + paginação `skip`/`limit` |
| GET | `/tarefas/{id}` | Detalhe da tarefa |
| PATCH | `/tarefas/{id}` | Atualização parcial; impede remover os dois vínculos ao mesmo tempo (tarefa não pode ficar "solta"); exige titularidade (ver seção 5) |
| DELETE | `/tarefas/{id}` | Remove a tarefa (hard delete); exige titularidade (ver seção 5) |

### `/health` — Monitoramento
| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Executa `SELECT 1` no banco e confirma que a API e o banco estão no ar |

### Documentação automática

Com o servidor rodando, o FastAPI gera sozinho (a partir dos schemas Pydantic e type hints):
- **Swagger UI** interativo em `/docs` (permite testar as rotas direto do navegador, inclusive autenticar com o botão "Authorize");
- **ReDoc** em `/redoc` (documentação em formato de leitura).

---

## 7. Validação de dados com Pydantic (schemas)

Cada módulo tem três tipos de schema, seguindo um padrão consistente:

- **`...Create`** — o que o cliente **envia** para criar um registro. Tem as validações mais estritas (`Field(min_length=..., max_length=...)`, `Literal[...]` para campos tipo enum, `EmailStr` para e-mail);
- **`...Update`** — igual ao `Create`, mas **todos os campos opcionais** (usado em `PATCH`, junto com `model_dump(exclude_unset=True)` para só atualizar o que foi de fato enviado);
- **`...Out`** — o que a API **devolve**. Usa `ConfigDict(from_attributes=True)` para converter direto de um objeto SQLAlchemy para JSON, e **nunca** inclui campos sensíveis (ex.: `UsuarioOut` nunca devolve `senha_hash`).

Exemplo de validação com `Literal` (funciona como um "enum" do Pydantic, documentado automaticamente no Swagger como lista de valores aceitos):

```python
Especie: TypeAlias = Literal["Cachorro", "Gato", "Outros"]
```

Se o cliente enviar `"especie": "Passarinho"`, o FastAPI responde automaticamente com `422 Unprocessable Entity`, sem precisar de nenhum `if` manual no código da rota.

---

## 8. Testes automatizados

Stack de testes: **Pytest** + **TestClient** do FastAPI (que usa `httpx` por baixo).

### Estratégia: banco SQLite em memória

Em vez de testar contra o Postgres real (lento e arriscado — poderia sujar dados), os testes usam SQLite 100% em memória, configurado em [tests/conftest.py](tests/conftest.py):

- `StaticPool` garante que todo o teste usa a **mesma** conexão (sem isso, cada acesso ao SQLite em memória criaria um banco novo e vazio);
- A fixture `db_session` cria todas as tabelas antes do teste e as apaga depois — cada teste começa "do zero";
- A fixture `client` substitui a dependência `get_db` da aplicação real (`app.dependency_overrides[get_db] = ...`) — é o mesmo app do `app/main.py`, só trocando de onde ele busca a sessão do banco. Esse é o uso mais didático de **injeção de dependências**: como as rotas pedem `db: Session = Depends(get_db)` em vez de importar o banco direto, é possível "enganar" a aplicação em teste sem mudar nenhuma linha das rotas;
- A fixture `criar_usuario` é uma fábrica que cadastra um usuário via API (cada chamada usa um e-mail novo, numerado automaticamente) para os testes que precisam de um usuário já existente.

### Cobertura atual

| Arquivo | O que testa |
|---|---|
| `test_usuarios.py` | CRUD de usuários, e-mail duplicado, validação de senha |
| `test_animais.py` | Autenticação, CRUD de animais, validação de espécie/fotos, gestão de fotos (adicionar/substituir/remover) |
| `test_ocorrencias.py` | Autenticação obrigatória, titularidade (`403` para quem não é o autor), filtro "meus casos", máquina de estados, soft delete |
| `test_tarefas.py` | Vínculo obrigatório (ocorrência e/ou animal), titularidade (responsável/dono da ocorrência ou animal/`ong`), filtros (status/prioridade/responsável/atrasadas), atualização e remoção |
| `test_adocao.py` | Autenticação, perfil `ong`, titularidade (inclusive `ong` como moderadora de anúncios de outra `ong`), máquina de estados, soft delete |
| `test_campanhas.py` | CRUD de campanhas e itens, titularidade, máquina de estados (`aberta → concluida`) |
| `test_voluntarios.py` | CRUD de disponibilidade, regra "usuário precisa ser voluntário" e titularidade |
| `test_security.py` | Hash e verificação de senha (teste unitário, sem tocar no banco) |
| `test_health.py` | Endpoint `/health` |

> `test_rotas_pendentes.py` foi removido: guardava o contrato placeholder de rotas que hoje já estão todas implementadas.

Todos os arquivos de teste que chamam rotas protegidas têm sua própria função local `_auth_headers(client, email, senha="senha123")`, que faz `POST /auth/login` e devolve o header `Authorization: Bearer <token>` — é uma pequena duplicação proposital (ver pendência de consolidação na seção 11), mas garante que `pytest tests/` passa 100% hoje (98 testes).

Comandos principais:
```bash
python -m pytest tests/ -v          # roda tudo, com detalhes
python -m pytest tests/ -k "foto"   # só testes com "foto" no nome
python -m pytest tests/ -x          # para no primeiro erro
```

---

## 9. Configuração e ambientes

Variáveis lidas de `.env` (via `pydantic-settings`, classe `Settings` em [app/core/config.py](app/core/config.py)):

| Variável | Uso |
|---|---|
| `DATABASE_URL` | String de conexão Postgres (formato `postgresql+psycopg://usuario:senha@host:porta/banco`) |
| `APP_NAME` | Nome exibido no Swagger |
| `SECRET_KEY` | Chave usada para assinar/validar os JWTs — **obrigatória**, sem default (não é razoável ter um valor padrão para segredo de assinatura) |
| `ALGORITHM` | Algoritmo de assinatura do JWT (padrão `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Validade do token (padrão 60 min) |

Dois ambientes de banco:
- **Desenvolvimento local**: Docker Compose sobe um Postgres 16 na porta 5432 e já roda `01_schema.sql` + `02_seed.sql` automaticamente na primeira inicialização (via volume `./database:/docker-entrypoint-initdb.d`);
- **Produção**: Postgres gerenciado na **Neon.tech** (serverless) — por isso o `engine` usa `pool_pre_ping=True`, que testa a conexão antes de cada uso e evita erros de "conexão morta" (comuns em bancos serverless que hibernam).

---

## 10. Conceitos para estudar antes da apresentação

Se for explicar o projeto para uma banca/professor, estes são os pontos que normalmente geram pergunta:

1. **O que é REST e por que a API segue esse estilo** — recursos (`/animais`, `/usuarios`) representados por URLs, métodos HTTP com significado (GET lê, POST cria, PATCH atualiza parcialmente, DELETE remove), e códigos de status (`201 Created`, `404 Not Found`, `409 Conflict`, `204 No Content`);
2. **ORM vs SQL puro** — por que o SQLAlchemy existe (produtividade, portabilidade entre Postgres/SQLite, proteção automática contra SQL injection) e o que ele faz por baixo dos panos (gera o SQL a partir do Python);
3. **Injeção de dependências do FastAPI** — por que `Depends()` facilita tanto testar quanto reaproveitar lógica (autenticação, conexão com banco);
4. **Diferença entre autenticação e autorização** — autenticação = "quem é você" (JWT prova isso); autorização = "o que você pode fazer" (`tipo_perfil` decide isso);
5. **Por que hash de senha com salt + muitas iterações** — nunca se guarda senha em texto puro; o salt impede que duas senhas iguais gerem o mesmo hash; as iterações tornam ataques de força bruta mais lentos;
6. **Stateless (JWT) vs sessão com estado** — trade-off entre escalabilidade (JWT) e capacidade de revogar um token antes do prazo (sessão);
7. **Soft delete vs hard delete** — `/adocao` e `/usuarios`/`/animais` usam estratégias diferentes (cancelado vs removido de fato) — vale explicar o motivo de negócio em cada caso;
8. **Por que os testes usam SQLite em memória** — velocidade e isolamento, sem tocar no banco de produção;
9. **Separação em camadas (router/schema/model)** — facilita manutenção: trocar banco, trocar formato de resposta, ou adicionar regra de negócio sem precisar tocar nas outras camadas.

---

## 11. Próximos passos do MVP (pendências conhecidas)

### Já concluído

- [x] Autenticação via JWT (`/auth/login`, `get_current_user`, `exigir_perfis`);
- [x] `/animais` com fotos (1 a 10 por animal);
- [x] `/adocao` (anúncios de adoção), com soft delete e máquina de estados (`disponivel → adotado → cancelado`);
- [x] `/campanhas` (doações) e itens de campanha, com máquina de estados (`aberta → concluida`);
- [x] `/voluntarios` (disponibilidade);
- [x] `/ocorrencias` (perdido/encontrado/resgate), com máquina de estados, busca geográfica (Haversine) e privacidade de coordenadas;
- [x] `/tarefas` de cuidado, com vínculo obrigatório a ocorrência e/ou animal;
- [x] **Checagem de titularidade padronizada** em `/campanhas`, `/voluntarios`, `/adocao` e `/tarefas` (antes só existia em `/ocorrencias` — ver seção 5);
- [x] **Suíte de testes 100% passando** (98 testes) — `test_campanhas.py`, `test_usuarios.py` e `test_voluntarios.py` foram corrigidos para enviar `Authorization: Bearer <token>`, `test_rotas_pendentes.py` (obsoleto) foi removido e `test_adocao.py` foi criado do zero;
- [x] `README.md` sincronizado (checklist de MVP, tabela de testes e `.env` de exemplo com `SECRET_KEY`).

Todos os módulos funcionais do escopo de MVP descrito no documento de concepção do MAPAW já têm rota implementada e testada. As pendências reais hoje são as de maior escopo, que ainda exigem novas tabelas/rotas:

### Funcionalidades do documento de concepção ainda não modeladas

- [ ] **"Participação em resgate"** (seção 8 do documento MAPAW): relação entre uma ocorrência e o voluntário que se ofereceu/assumiu o caso. Hoje `ocorrencias` só guarda o autor do chamado (`usuario_id`); não há como registrar quem assumiu ajudar;
- [ ] **Moderação de denúncias e campanhas potencialmente fraudulentas** (seção 10 do documento MAPAW) — não há modelo, rota nem regra de negócio para isso ainda;
- [ ] Pipeline de CI (ex.: GitHub Actions rodando `pytest` a cada push/PR) — hoje os testes só rodam localmente.

### Dívida técnica menor (não bloqueia o MVP)

- [ ] A função `_auth_headers(client, email, senha)` está duplicada, idêntica, em cinco arquivos de teste (`test_animais.py`, `test_ocorrencias.py`, `test_tarefas.py`, `test_campanhas.py`, `test_usuarios.py`, `test_voluntarios.py`, `test_adocao.py`); poderia virar uma fixture única em `tests/conftest.py`;
- [ ] Alguns checks de "FK inexistente" em `POST /voluntarios` (usuário inexistente) e `POST /adocao` (responsável inexistente) ficaram **inalcançáveis** depois que a checagem de titularidade passou a exigir `usuario_id/responsavel_id == usuario_atual.id` antes — quem está autenticado sempre existe, então esse branch de "404 por FK inexistente" nunca mais dispara nesses dois pontos. Não quebra nada hoje, mas é código morto a limpar;
- [ ] `POST /adocao` não valida se `animal_id` existe antes de gravar o anúncio (diferente de `/ocorrencias` e `/tarefas`, que validam `animal_id`) — em Postgres isso provavelmente vira um erro `500` por violação de FK em vez de um `404` tratado.
