# Arquitectura da HAWRAF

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

O Backend é uma só API FastAPI, dividida em três domínios. Cada domínio usa as mesmas camadas:

- `api/v1/endpoints/`: entradas HTTP e contratos de rotas.
- `services/`: regras de negócio.
- `repositories/`: acesso a dados.
- `models/`: entidades persistidas.
- `schemas/`: validação e serialização com Pydantic.

E partilha estas pastas:

- `core/`: configurações, permissões, erros, logs e barramento de eventos.
- `db/`: engine, sessão e classe base SQLAlchemy.
- `contracts/`: funções que um domínio oferece aos outros.
- `jobs/`: tarefas periódicas (prazo de 120 segundos, documentos a vencer, pagamentos pendentes).
- `ml/`: modelo de previsão de chegada.

A rota `/health` serve para confirmar que o processo da API está disponível. O endpoint `/api/v1/health` mantém uma versão equivalente sob o namespace da API.

## Base de dados

A ligação PostgreSQL é criada com SQLAlchemy e configurada pela variável `DATABASE_URL`. A aplicação suporta connection strings Neon que terminam em `?sslmode=require`.

O Alembic utiliza os metadados SQLAlchemy para gerar e aplicar migrações futuras. Nenhuma credencial real deve ser guardada no repositório.

As migrações são geradas por uma só pessoa (Henrique), uma vez por dia, para não haver duas com a mesma origem.

## Decisões de base

| Tema | Decisão | Porquê |
|---|---|---|
| Estilo | Uma só API FastAPI, dividida em três domínios com fronteiras claras | Em 11 dias, vários serviços separados só acrescentavam trabalho |
| Camadas | endpoint → service → repository → model. Schemas Pydantic na entrada e na saída | É a estrutura que já existe no repositório |
| Ligação entre domínios | Funções de contrato e eventos internos síncronos, na mesma transacção | Cada pessoa trabalha sem tocar no código das outras |
| Base de dados | PostgreSQL no Neon, SQLAlchemy 2 e Alembic | Já configurado no projecto |
| Estado do pedido | Muda só pela função change_state | Garante transições válidas e histórico completo (RN23) |
| Dinheiro | Numeric(12,2) e Decimal, em Kz. Movimentos nunca se apagam | RNF20 e auditoria da carteira |
| Repetições | Chave de idempotência em pedidos, pagamentos e sincronização | RNF11: a rede móvel falha e a aplicação repete envios |
| Prazos (120 s, vencimentos) | Tarefa periódica no processo da API, com o prazo gravado na base de dados | Um reinício do servidor não perde prazos |
| Localização | PostGIS para filtrar e ordenar por distância. Latitude e longitude ficam em colunas normais; só a consulta da pesquisa usa PostGIS. Haversine nos testes em SQLite | Distância calculada na base, sem obrigar ninguém a instalar PostgreSQL |
| Tempo real | WebSockets, num canal por utilizador. Consultar o estado a cada 3 a 5 segundos fica como recurso | O cliente vê logo as mudanças; se a ligação cair, a RNF07 continua cumprida |
| Previsão de chegada | Cálculo base primeiro; Google Maps (Routes API) e modelo de Machine Learning (Pandas e scikit-learn) por cima, com recurso ao cálculo | O fluxo nunca depende do modelo nem do Google |
| Optimização | Google OR-Tools, em vez do SciPy | Resolve a atribuição de vários pedidos com restrições (RF74) |
| Pagamentos | Um só fornecedor, AppyPay ou IZI Pay, em Sandbox, atrás de uma interface. Registo manual como recurso | O pagamento funciona mesmo sem as credenciais do fornecedor |
| Push | Expo Push API, depois de guardar a notificação | Uma falha no envio não perde a notificação |

## Serviços externos

Regra comum: nenhum serviço externo pode parar o pedido. Cada um fica atrás de uma interface, com limite de tempo e recurso, e as chaves ficam só no `.env` do servidor. Sem chave configurada, usa-se o recurso.

| Serviço | Para quê | Tarefa | O que é preciso ter | Recurso se falhar |
|---|---|---|---|---|
| AppyPay ou IZI Pay (Sandbox) | Cobrar e confirmar o pagamento | H06 | Conta de comerciante, credenciais de Sandbox e documentação da API | Registo com método e referência, confirmado manualmente |
| Expo Push API | Avisar com a aplicação fechada | H04 | Token do telemóvel, enviado pela aplicação | Notificação na lista e no WebSocket |
| Google Maps Platform (Routes API) | Distância e tempo por estrada | A06 | Chave de API e facturação activa no Google Cloud | PostGIS ou Haversine e velocidade média |

O Google recebe só coordenadas, nunca nomes nem contactos (RNF15). Chama-se apenas para as empresas já filtradas pelo PostGIS, para limitar o custo.

## Tempo real (WebSockets)

- Endpoint `WS /api/v1/ws`, um canal por utilizador autenticado. O token vai na primeira mensagem, nunca no endereço, para não ficar nos logs.
- Envia mudanças de estado, notificações e a posição do funcionário. Cada utilizador recebe só o que pode ver por HTTP.
- A mensagem só sai depois de a transacção ser gravada.
- As ligações ficam em memória, por isso a API corre com um só processo. O agendador já o exige.

Ao ligar, a aplicação tem 10 segundos para enviar `{"type": "auth", "token": "<access_token>"}`. O servidor responde `{"type": "ready"}` e, a partir daí, só ele envia:

| `type` | `data` |
|---|---|
| `notification` | O mesmo objecto de `GET /notifications` |
| `state_changed` | `request_id`, `state` |
| `location_updated` | `request_id`, `latitude`, `longitude` |

| Código de fecho | Significado | O que a aplicação faz |
|---|---|---|
| 4401 | Token inválido ou sessão terminada | Renova o token e volta a ligar; se falhar, pede o início de sessão |
| 4403 | Conta suspensa ou perfil desligado | Não volta a ligar |
| 1013 | A aplicação não está a ler as mensagens | Volta a ligar |

O que acontecer com a ligação em baixo não é reenviado: depois de cada `ready`, a aplicação consulta `GET /notifications` e o pedido.

## Avisos no telemóvel (Expo Push)

- Depois de iniciar sessão, a aplicação envia `{"token": "ExponentPushToken[...]"}` para `POST /notifications/push-token`. `DELETE` no mesmo endereço, sem corpo, deixa de receber.
- O token pertence à sessão: ao sair, ao revogar ou ao suspender a conta, o telemóvel deixa de receber.
- O campo `data` do aviso leva `id`, `event` e `request_id`, para a aplicação abrir o ecrã certo.

## Domínios e tabelas

| Domínio | Tabelas | O que garante | Dono |
|---|---|---|---|
| Pedidos | vehicles, assistance_requests, request_problems, request_events, assignments, diagnoses, quotes, quote_items, qr_tokens, location_pings, reviews | Um pedido tem no máximo uma atribuição aceite e segue sempre estados válidos | Raquel |
| Empresas | companies, company_documents, employees, categories, problems, company_services, availability, wallets, wallet_movements, commissions | Só empresa elegível aparece; o saldo é a soma dos movimentos | Ângela |
| Plataforma | users, sessions, verification_codes, notifications, push_tokens, audit_logs, payments, complaints, reports, sync_operations | Cada utilizador vê só o que lhe cabe; nada é cobrado duas vezes | Henrique |

Um domínio não lê as tabelas de outro. A única excepção são os relatórios, só em leitura.

## Estados do pedido

Proposta a fechar na tarefa R01. O estado muda só pela função `change_state`, que grava cada mudança em `request_events`.

| Estado | Pode passar a | Quando muda |
|---|---|---|
| `draft` (rascunho) | `confirmed`, `cancelled` | O cliente confirma o resumo |
| `confirmed` (confirmado) | `assigning`, `cancelled` | O cliente escolhe a empresa |
| `assigning` (a atribuir) | `accepted`, `no_provider`, `cancelled` | Um funcionário aceita em 120 segundos, ou passa ao seguinte |
| `no_provider` (sem prestador) | `assigning`, `cancelled` | O cliente escolhe outra empresa; os dados mantêm-se |
| `accepted` (aceite) | `on_the_way`, `assigning`, `cancelled` | O funcionário parte, ou fica indisponível |
| `on_the_way` (a caminho) | `arrived`, `assigning`, `cancelled` | O funcionário chega |
| `arrived` (no local) | `diagnosing`, `cancelled` | O QR Code é validado. Cancelar aqui pode ter taxa já aceite |
| `diagnosing` (em diagnóstico) | `awaiting_approval`, `in_progress`, `cancelled` | Orçamento enviado, ou serviço de preço fixo já aceite |
| `awaiting_approval` (aguarda aprovação) | `in_progress`, `diagnosing`, `interrupted`, `cancelled` | O cliente aceita ou rejeita. Cancelar só se o serviço ainda não começou |
| `in_progress` (em serviço) | `awaiting_approval`, `awaiting_confirmation`, `interrupted` | Trabalho extra exige nova aprovação |
| `awaiting_confirmation` (aguarda confirmação) | `completed` | O cliente ou a administração confirma |
| `interrupted` (interrompido) | `completed` | Trabalhos e valores devidos registados e aceites |
| `completed` (concluído) | `paid` | Só com pagamento confirmado; até lá fica pendente |
| `paid` (pago), `cancelled` (cancelado) | Nenhum | Estados finais |

## Contratos entre domínios

Até à data indicada, usa-se a versão provisória.

| Função | O que faz | Fornece | Usam | Tarefa | Real a partir de | Versão provisória |
|---|---|---|---|---|---|---|
| `get_current_user()` | Devolve o utilizador autenticado | Henrique | Raquel, Ângela | H03 | 02/01 | Utilizador fixo, escolhido por cabeçalho nos testes |
| `require_role(papel)` | Bloqueia quem não tem o papel | Henrique | Raquel, Ângela | H03 | 02/01 | Deixa passar |
| `publish(evento), subscribe(evento, função)` | Envia e recebe eventos entre domínios | Henrique | Todos | H01 | 30/12 | Não precisa |
| `save_file(ficheiro)` | Guarda um ficheiro e devolve a referência | Henrique | Ângela | H01 | 30/12 | Não precisa |
| `audit(actor, acção, entidade, id)` | Regista uma operação relevante | Henrique | Raquel, Ângela | H05 | 03/01 | Escreve só no log |
| `get_problems(ids)` | Devolve problemas, categoria e avisos | Ângela | Raquel | A02 | 31/12 | Lista fixa de 3 problemas |
| `search_companies(local, problemas)` | Empresas elegíveis, ordenadas, com preço, distância e chegada | Ângela | Raquel | A06 | 04/01 | Duas empresas fixas |
| `get_eligible_employees(empresa, pedido)` | Funcionários que podem receber o pedido | Ângela | Raquel | A05 | 03/01 | Dois funcionários fixos |
| `rank_employees(funcionários, pedido)` | Ordena do mais ao menos adequado | Ângela | Raquel | A10 | 07/01 | Ordena por distância |
| `reserve_capacity(funcionário), release_capacity(funcionário)` | Ocupa e liberta o funcionário | Ângela | Raquel | A05 | 03/01 | Não faz nada |
| `estimate_arrival(origem, destino, hora)` | Previsão de chegada em minutos | Ângela | Raquel | A06 | 04/01 | Distância a dividir por 25 km/h. A A11 melhora-a sem mudar a função |
| `refund_commission(pedido, valor)` | Cria o estorno na carteira | Ângela | Henrique | A08 | 05/01 | Escreve só no log |
| `get_request(id), get_final_amount(id)` | Estado, participantes e valor aprovado do pedido | Raquel | Ângela, Henrique | R08 | 06/01 | Pedido fixo concluído, de 20.000 Kz |
| `get_rating_average(empresa ou funcionário)` | Média e número de avaliações | Raquel | Ângela | R11 | 07/01 | Devolve sem avaliações |

## Eventos

Os eventos são internos e síncronos, na mesma transacção.

| Evento | Quando acontece | Publica | Reagem | Tarefa | O que se faz |
|---|---|---|---|---|---|
| `RequestCreated` | Pedido confirmado pelo cliente | Raquel | Henrique | R03 | Notificar |
| `AssignmentOffered` | Funcionário recebe uma atribuição | Raquel | Henrique | R06 | Notificar o funcionário |
| `StateChanged` | Qualquer mudança de estado | Raquel | Henrique | R04 | Notificar cliente e empresa |
| `QuoteSubmitted`, `QuoteDecided` | Orçamento enviado ou decidido | Raquel | Henrique | R05 | Notificar a outra parte |
| `RequestCompleted` | Conclusão confirmada, com valor final | Raquel | Ângela, Henrique | R08 | Cobrar comissão; abrir pagamento |
| `LocationUpdated` | Nova posição em atendimento activo | Raquel | Henrique | R10 | Enviar ao cliente por WebSocket, sem guardar notificação |
| `PaymentConfirmed` | Pagamento com prova válida | Henrique | Raquel | H06 | Passar o pedido a pago |
| `CompanyStatusChanged` | Empresa aprovada, rejeitada ou suspensa | Ângela | Henrique | A09 | Notificar e auditar |
| `DocumentExpiring` | Documento a 30, 15, 7 ou 1 dia do fim | Ângela | Henrique | A09 | Notificar a empresa |
| `UserSuspended` | Conta suspensa pelo administrador | Henrique | Ângela | H05 | Retirar da pesquisa e da atribuição |

### Dados dos eventos

Cada evento leva um dicionário: `publish("StateChanged", {"db": db, "recipients": [...], ...})`. Quem publica fá-lo antes do `commit`.

- `db`: a sessão da operação. Quem reage usa-a sem fazer `commit`.
- `recipients`: ids de `users` a notificar. Quem publica escolhe, porque conhece os participantes.

| Evento | Campos, além de `db` e `recipients` |
|---|---|
| `RequestCreated`, `AssignmentOffered`, `QuoteSubmitted` | `request_id` |
| `StateChanged` | `request_id`, `state` (o estado novo, como na tabela de estados) |
| `QuoteDecided` | `request_id`, `accepted` (verdadeiro ou falso) |
| `CompanyStatusChanged` | `status` (`approved`, `rejected` ou `suspended`), `reason` (opcional) |
| `DocumentExpiring` | `document` (nome), `days_left` |
| `LocationUpdated` | `request_id`, `latitude`, `longitude` (não gera notificação) |

Se faltar um campo, a operação falha com uma mensagem que diz qual. Os estados `confirmed` e `awaiting_approval` não notificam por `StateChanged`, porque já têm evento próprio.

## Ligar e desligar áreas

A configuração `ENABLED_AREAS`, em `core/config.py`, define os módulos e perfis activos. Um módulo desligado não regista os seus routers e devolve 404. Um perfil desligado é recusado por `require_role`. As dependências entre áreas estão na aba Áreas do cronograma.

## Documentos relacionados

- `Requisitos.md`: especificação de requisitos.
- `Tarefas Raquel.md`, `Tarefas Ângela.md` e `Tarefas Henrique.md`: implementação por pessoa.
