# HAWRAF — Socorro na Estrada

HAWRAF é uma plataforma de assistência rodoviária que liga condutores com problemas nos seus veículos a mecânicos e operadores de reboque. A aplicação permitirá solicitar ajuda, partilhar localização GPS e acompanhar pedidos de assistência.

Nesta fase inicial, o projecto contém apenas a estrutura base das aplicações. Os módulos completos de condutores, prestadores, assistência e administração serão implementados posteriormente.

## Tecnologias

### Frontend

- React Native
- Expo
- TypeScript
- React Navigation
- Axios

### Backend

- Python 3.12+
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- Uvicorn

### Base de dados

- PostgreSQL
- Neon Database

## Arquitectura

O repositório está dividido em duas aplicações independentes:

- `frontend/`: aplicação móvel desenvolvida com Expo e React Native.
- `backend/`: API REST desenvolvida com FastAPI.
- `docs/`: documentação técnica do projecto.

A comunicação será feita por HTTP com JSON. A URL da API é configurada no Frontend e as credenciais da base de dados são configuradas no Backend através de variáveis de ambiente.

## Estrutura de pastas

```text
Socorro-Na-Estrada/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── repositories/
│   ├── alembic/
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── screens/
│   │   ├── navigation/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── contexts/
│   │   ├── types/
│   │   ├── constants/
│   │   └── utils/
│   ├── App.tsx
│   ├── app.json
│   └── package.json
├── docs/
├── .gitignore
└── README.md
```

## Requisitos

- Python 3.12 ou superior
- Node.js 20 ou superior
- npm
- Conta Neon Database para utilizar PostgreSQL na nuvem
- Expo Go ou emulador Android/iOS

## Configurar o Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite `backend/.env` e substitua os valores pelos dados da sua base Neon. Nunca faça commit deste ficheiro.

Inicie a API:

```powershell
uvicorn app.main:app --reload
```

A documentação interactiva ficará disponível em `http://localhost:8000/docs`.

Endpoints iniciais:

- `GET /` — informações básicas da aplicação.
- `GET /health` — estado da API.

## Executar os testes do Backend

Na pasta `backend`:

```powershell
pytest
```

## Configurar o Frontend

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm start
```

A variável `EXPO_PUBLIC_API_URL` deve apontar para o Backend. Para testes no dispositivo físico, use o endereço IP da máquina onde o Backend está a correr, por exemplo `http://192.168.1.20:8000`.

## Configuração da Neon Database

1. Crie um projecto PostgreSQL no Neon.
2. Copie a connection string fornecida pelo Neon.
3. Defina a seguinte variável no `backend/.env`:

```text
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST/DATABASE?sslmode=require
```

4. Execute as migrações futuras com Alembic:

```powershell
cd backend
alembic upgrade head
```

Não é necessária uma ligação à base de dados para iniciar esta estrutura inicial ou executar o teste básico da API.

## Variáveis de ambiente

O Backend utiliza `backend/.env.example`:

- `APP_NAME`: nome da aplicação.
- `APP_ENV`: ambiente de execução.
- `DATABASE_URL`: URL PostgreSQL da Neon Database.
- `SECRET_KEY`: chave secreta reservada para funcionalidades futuras.

O Frontend utiliza `frontend/.env.example`:

- `EXPO_PUBLIC_API_URL`: endereço base da API.

Consulte `docs/architecture.md` para detalhes sobre a comunicação entre Frontend e Backend.
