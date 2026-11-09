# 🐾 Resgata App - Backend

> API RESTful desenvolvida com **FastAPI** e **PostgreSQL** para o projeto **Resgata App**, uma plataforma focada na gestão de animais perdidos, resgates, adoção responsável, campanhas de doação e coordenação de voluntariado.

---

## 🚀 Tecnologias Utilizadas

* **Python 3.10+**
* **FastAPI** (Framework web moderno e de alta performance)
* **SQLAlchemy** (ORM para mapeamento objeto-relacional)
* **PostgreSQL** (Banco de dados relacional hospedado na nuvem via **Neon.tech**)
* **Uvicorn** (Servidor ASGI)
* **Pydantic** (Validação de dados)

---

## 📁 Estrutura do Projeto

```text
resgata-app/
├── app/
│   ├── __init__.py
│   ├── database.py       # Configuração da conexão com o PostgreSQL e sessão do SQLAlchemy
│   └── models.py         # Modelos das tabelas do banco de dados (SQLAlchemy)
├── .env                  # Variáveis de ambiente (credenciais do banco)
├── .gitignore            # Arquivos ignorados pelo Git
├── main.py               # Ponto de entrada da aplicação FastAPI e rotas iniciais
└── README.md             # Documentação do projeto

```

---

## ⚙️ Como Executar o Projeto Localmente

Siga os passos abaixo para configurar e rodar o backend na tua máquina:

### 1. Clonar o repositório

```bash
git clone [https://github.com/teu-usuario/resgata-app.git](https://github.com/teu-usuario/resgata-app.git)
cd resgata-app

```

### 2. Criar e ativar um ambiente virtual

* **No Windows (CMD/PowerShell):**
```bash
python -m venv venv
venv\Scripts\activate

```


* **No Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate

```



### 3. Instalar as dependências

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic python-dotenv

```

### 4. Configurar as Variáveis de Ambiente

Cria um ficheiro chamado `.env` na raiz do projeto e adiciona a string de conexão com o banco de dados PostgreSQL (Neon.tech):

```env
DATABASE_URL=postgresql://seu_usuario:sua_senha@seu-host.neon.tech/resgata-app?sslmode=require

```

### 5. Iniciar o Servidor

Executa o comando abaixo para colocar a API a rodar em modo de desenvolvimento:

```bash
python -m uvicorn main:app --reload

```

A aplicação estará acessível em: `http://127.0.0.1:8000`

---

## 📄 Documentação da API (Swagger / ReDoc)

Com o servidor a rodar, podes testar os endpoints diretamente pelo navegador através da documentação interativa do Swagger UI:

* **Swagger UI:** [http://127.0.0.1:8000/docs](https://www.google.com/search?q=http://127.0.0.1:8000/docs)
* **ReDoc:** [http://127.0.0.1:8000/redoc](https://www.google.com/search?q=http://127.0.0.1:8000/redoc)

---

## 🎯 Próximos Passos do MVP

* [ ] Implementar rotas de cadastro e listagem de Usuários (`/usuarios`).
* [ ] Implementar rotas de Registo e Gestão de Animais (`/animais`).
* [ ] Adicionar sistema de autenticação via JWT.
* [ ] Criar módulos para Ocorrências e Campanhas de Doação.