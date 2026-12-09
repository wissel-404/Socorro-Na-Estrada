# Arquitectura inicial da HAWRAF

## Visão geral

HAWRAF é organizada em duas aplicações independentes:

```text
Aplicação React Native / Expo
        |
        | HTTP + JSON
        v
API FastAPI
        |
        | SQLAlchemy
        v
PostgreSQL / Neon Database
```

Frontend e Backend podem ser desenvolvidos, executados e testados separadamente.

## Frontend

O Frontend utiliza React Native com Expo e TypeScript. As responsabilidades estão separadas em:

- `screens/`: composição dos ecrãs.
- `components/`: componentes reutilizáveis.
- `navigation/`: configuração das rotas.
- `services/`: clientes HTTP e integrações externas.
- `contexts/`: estado partilhado, incluindo preparação para autenticação.
- `hooks/`, `types/`, `constants/` e `utils/`: lógica auxiliar e contratos tipados.

A comunicação HTTP será centralizada no cliente Axios em `src/services/api.ts`. A URL é fornecida pela variável `EXPO_PUBLIC_API_URL`.

## Backend

O Backend utiliza FastAPI e está organizado por responsabilidades:

- `api/v1/endpoints/`: entradas HTTP e contratos de rotas.
- `core/`: configurações e componentes transversais.
- `db/`: engine, sessão e classe base SQLAlchemy.
- `models/`: entidades persistidas.
- `schemas/`: validação e serialização com Pydantic.
- `services/`: regras de negócio.
- `repositories/`: acesso a dados.

A rota `/health` serve para confirmar que o processo da API está disponível. O endpoint `/api/v1/health` mantém uma versão equivalente sob o namespace da API.

## Base de dados

A ligação PostgreSQL é criada com SQLAlchemy e configurada pela variável `DATABASE_URL`. A aplicação suporta connection strings Neon que terminam em `?sslmode=require`.

O Alembic utiliza os metadados SQLAlchemy para gerar e aplicar migrações futuras. Nenhuma credencial real deve ser guardada no repositório.

## Preparação de módulos futuros

A estrutura permite adicionar posteriormente:

- Autenticação e perfis de condutor e prestador.
- Registo de veículos e documentos.
- Pedidos de assistência e estados.
- Localização GPS e pesquisa geográfica.
- Gestão de disponibilidade e preços.
- Administração, verificação e comissões.

Esses módulos devem ser implementados em schemas, modelos, repositórios, serviços e endpoints separados, sem concentrar lógica no ficheiro `main.py`.
