# CLAUDE.md — HAWRAF, Socorro na Estrada

> Lê este ficheiro antes de qualquer tarefa. Actualizado a 02/01/2027 com as tecnologias da secção 4.
> Substitui o plano T01 a T34. Se encontrares códigos T ou regras antigas noutro ficheiro, valem os documentos abaixo.

## 1. Onde está cada coisa

| Ficheiro | Para quê |
|---|---|
| `docs/Requisitos.md` | Os 172 requisitos da ERS (RF, RN e RNF). **É a fonte das regras de negócio** |
| `docs/architecture.md` | Arquitectura, estados do pedido, contratos e eventos entre domínios |
| `docs/Tarefas Raquel.md`, `docs/Tarefas Ângela.md`, `docs/Tarefas Henrique.md` | Passos, ficheiros, endpoints e critério de conclusão de cada tarefa |
| `docs/Cronograma back-end HAWRAF.xlsx` | Cópia da folha de cálculo. O estado das tarefas actualiza-se na folha original |
| `feito.md` | Registo do que já foi criado. A divisão por três pessoas que lá está é antiga |

Em caso de conflito: `Requisitos.md`, depois este ficheiro, depois os restantes.

## 2. O projecto

HAWRAF é uma plataforma de assistência rodoviária em Luanda, com zona piloto no Camama. O cliente regista o veículo, descreve a avaria, compara empresas e escolhe uma. O sistema atribui um funcionário dessa empresa, que valida a chegada por QR Code, faz o diagnóstico, apresenta o orçamento e conclui o serviço. O cliente paga no fim.

- **Perfis:** cliente, funcionário, empresa e administrador.
- **Moeda:** kwanza (Kz). **Língua:** português europeu/angolano ("ficheiro", "utilizador", "actualizar").
- **Âmbito deste plano:** só o back-end. A aplicação móvel, que inclui a RF81 e as RNF12 a RNF14, ainda não tem responsável aqui.

## 3. Equipa e domínios

| Pessoa | Domínio | Inclui | Tarefas | Horas |
|---|---|---|---|---|
| Raquel da Gama | Pedidos | veículos, pedido, estados, atribuição, QR Code, orçamentos, conclusão, histórico, avaliações | R01 a R14 | 55 h |
| Ângela Amaro | Empresas | registo, documentos, funcionários, serviços, preços, disponibilidade, pesquisa, carteira, comissão, previsão de chegada | A01 a A13 | 55 h |
| Henrique Mendes | Plataforma | contas, permissões, notificações, auditoria, pagamentos, reclamações, relatórios, publicação e ficheiros partilhados | H01 a H13 | 55 h |

## 4. Stack

| Área | Tecnologias |
|---|---|
| API | Python 3.12, FastAPI (REST e WebSockets), Pydantic, Uvicorn |
| Base de dados | PostgreSQL no Neon com PostGIS, SQLAlchemy 2, Alembic, Psycopg |
| Machine Learning (A11) | Pandas, scikit-learn |
| Optimização (A10) | Google OR-Tools |
| Pagamentos e validação | AppyPay ou IZI Pay em Sandbox (H06); QR Code com token assinado (R07) |
| Serviços externos | Expo Push API (H04), Google Maps Platform (A06) |
| Testes e CI | pytest, GitHub Actions |
| Front-end | React Native, Expo, TypeScript |

Nenhum serviço externo pode parar o pedido: cada um tem um recurso, descrito em `architecture.md`.

```powershell
cd backend
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest
```

## 5. Regras para não haver choques

1. **Antes de escrever código, confirma para quem estás a trabalhar** (Raquel, Ângela ou Henrique) e a tarefa. Altera só os ficheiros dessa pessoa.
2. Cada ficheiro tem um só dono. Se for precisa uma mudança noutro domínio, não a faças: diz o que pedir e a quem.
3. Um domínio não lê as tabelas de outro. Usa as funções de `app/contracts/` ou os eventos. Única excepção: os relatórios (H10), só em leitura.
4. `app/main.py`, `app/api/v1/router.py`, `app/core/`, `app/db/`, `app/models/__init__.py`, `requirements.txt` e `alembic/` são do Henrique.
5. **Só o Henrique gera migrações Alembic**, uma vez por dia, às 20h, depois de juntar os modelos do dia.
6. Chaves estrangeiras para outro domínio são permitidas (por exemplo `users.id`), mas não `relationship()` para modelos de outra pessoa.
7. Se a função de outro domínio ainda não existe, usa a versão provisória descrita em `architecture.md`.
8. Uma branch por tarefa, com o ID no nome (`feature/R05-orcamentos`). Pull request pequeno, revisto por outra pessoa, com o CI a passar.

## 6. Convenções de código

- Camadas: endpoint → service → repository → model. Sem SQLAlchemy nos endpoints e sem regras de negócio em `main.py`.
- Nomes de código em inglês. Mensagens ao utilizador em português.
- Erros em JSON padrão, registados em log sem palavras-passe nem dados sensíveis.
- Dinheiro em `Decimal` e `Numeric(12,2)`, nunca `float`.
- O estado do pedido muda só pela função `change_state`.
- Chave de idempotência em pedidos, pagamentos e sincronização.
- Permissões por perfil em todos os endpoints. Cada utilizador vê só os seus dados.
- Testes escritos junto com a funcionalidade.
- Nunca guardar ficheiros `.env` nem credenciais reais.

## 7. Regras de negócio que mais afectam o código

- O cliente escolhe a empresa; o sistema atribui o funcionário (RN06).
- O funcionário tem 120 segundos para aceitar. Sem resposta, passa a outro funcionário **da mesma empresa** (RN14, RN15).
- Só recebem pedidos empresas aprovadas, activas, com documentos válidos e saldo que cubra a comissão estimada (RN03, RN08, RN09, RN61).
- Comissão de 10% sobre o valor final, debitada na carteira da empresa: 20.000 Kz dá 2.000 Kz (RN07). A percentagem fica em configuração.
- Nenhum serviço personalizado começa sem orçamento aprovado, e cada alteração exige nova aprovação (RN19, RN20).
- Cancelar é grátis antes da chegada. Depois, só há taxa se foi mostrada e aceite (RN16). Um serviço iniciado interrompe-se, não se cancela (RN17).
- O pagamento é feito após a conclusão e só fica pago com confirmação válida (RN10, RN22).
- Reclamação após o pagamento, até 7 dias depois da conclusão (RN35).
- Avaliação de 1 a 5, separada para empresa e funcionário (RN12).

**Regras do plano antigo que já não se aplicam:** o primeiro prestador a aceitar fica com o pedido; comissão somada ao cliente; entrada de 10% a 30%; passar o pedido a outro prestador sem o cliente escolher; prestador individual sem empresa; cálculo do ponto de equilíbrio (não consta da ERS).

## 8. Calendário

De 30/12/2026 a **09/01/2027**, até 6 horas por pessoa e por dia. Feriado a 01/01.

| Data | Marco | O que tem de estar pronto |
|---|---|---|
| 30/12 | Arranque | Contratos fechados, routers criados, base de dados recriável, CI activo |
| 02/01 | Base | Autenticação, permissões, pedido, serviços e preços |
| 06/01 | Fluxo essencial | Todas as funcionalidades essenciais, do registo ao pagamento |
| 07/01 | Congelar | Fim de funcionalidades novas |
| 08/01 | Qualidade | Testes, segurança e carga |
| 09/01 | Entrega | Integração final e versão v1.0 publicada |

| ID | Tarefa | Início | Fim | Horas | Prioridade | Depende de |
|---|---|---|---|---|---|---|
| R01 | Contrato da API e estados do pedido | 30/12 | 30/12 | 3 | Essencial | — |
| R02 | Veículos do cliente | 30/12 | 30/12 | 3 | Essencial | — |
| R03 | Pedido: criação, localização e resumo | 31/12 | 02/01 | 6 | Essencial | R01 |
| R04 | Máquina de estados e registo de alterações | 02/01 | 02/01 | 4 | Essencial | R03 |
| R05 | Diagnóstico presencial e orçamentos | 03/01 | 03/01 | 6 | Essencial | R04 |
| R06 | Escolha da empresa e atribuição do funcionário | 04/01 | 04/01 | 6 | Essencial | R04, A03, A05 |
| R07 | Validação por QR Code | 05/01 | 05/01 | 2 | Essencial | R06 |
| R08 | Conclusão, cancelamento e interrupção | 05/01 | 06/01 | 5 | Essencial | R05, R06 |
| R09 | Consultas e histórico por perfil | 06/01 | 06/01 | 3 | Essencial | R04 |
| R10 | Localização do funcionário em atendimento | 06/01 | 06/01 | 2 | Complementar | R06 |
| R11 | Avaliações da empresa e do funcionário | 07/01 | 07/01 | 3 | Complementar | R08 |
| R12 | Alteração do pedido depois de criado | 07/01 | 07/01 | 3 | Complementar | R05, A06 |
| R13 | Testes do domínio Pedidos | 08/01 | 08/01 | 4 | Essencial | R12 |
| R14 | Integração final: pedidos | 08/01 | 09/01 | 5 | Essencial | R13 |
| A01 | Registo e perfil da empresa | 30/12 | 30/12 | 4 | Essencial | — |
| A02 | Catálogo: categorias, problemas e perguntas | 30/12 | 31/12 | 4 | Essencial | — |
| A03 | Funcionários e especialidades | 31/12 | 02/01 | 4 | Essencial | A01 |
| A04 | Serviços e preços | 02/01 | 02/01 | 4 | Essencial | A01, A02 |
| A05 | Disponibilidade e capacidade | 03/01 | 03/01 | 4 | Essencial | A03 |
| A06 | Pesquisa, distância e comparação de empresas | 03/01 | 04/01 | 6 | Essencial | A04, A05 |
| A07 | Carteira de comissões | 04/01 | 05/01 | 4 | Essencial | A01 |
| A08 | Cálculo e supervisão da comissão | 05/01 | 05/01 | 3 | Essencial | A07 |
| A09 | Documentos, aprovação e suspensão | 05/01 | 06/01 | 6 | Essencial | A01 |
| A10 | Optimização da atribuição | 06/01 | 07/01 | 3 | Complementar | A06 |
| A11 | Previsão de chegada com Machine Learning | 07/01 | 07/01 | 4 | Complementar | A06 |
| A12 | Testes do domínio Empresas | 08/01 | 08/01 | 4 | Essencial | A11 |
| A13 | Integração final: empresas e documentação | 08/01 | 09/01 | 5 | Essencial | A12 |
| H01 | Fundação: ficheiros partilhados, erros e CI | 30/12 | 30/12 | 6 | Essencial | — |
| H02 | Registo, início de sessão e sessões | 31/12 | 02/01 | 5 | Essencial | H01 |
| H03 | Perfis e controlo de acesso | 02/01 | 02/01 | 3 | Essencial | H02 |
| H04 | Notificações | 02/01 | 03/01 | 4 | Essencial | H01 |
| H05 | Administração de contas e auditoria | 03/01 | 03/01 | 4 | Essencial | H03 |
| H06 | Pagamentos | 04/01 | 04/01 | 6 | Essencial | H03 |
| H07 | Recuperação de senha e mudança de contacto | 05/01 | 06/01 | 4 | Complementar | H02, H04 |
| H08 | Reclamações e denúncias | 06/01 | 07/01 | 5 | Complementar | H06 |
| H09 | Publicação, HTTPS e cópias de segurança | 05/01 | 05/01 | 4 | Essencial | H01 |
| H10 | Relatórios e rendimentos | 07/01 | 07/01 | 3 | Complementar | H06, A08, R09 |
| H11 | Sincronização de dados offline | 07/01 | 07/01 | 2 | Complementar | H06 |
| H12 | Testes, segurança e carga | 08/01 | 08/01 | 4 | Essencial | H11 |
| H13 | Integração final: plataforma e entrega | 08/01 | 09/01 | 5 | Essencial | H12 |

Se faltar tempo, cortar primeiro nas Complementares, por esta ordem: H11, R12, H10, A10, R10, H07, R11, H08, A11. O corte não as retira da ERS: tem de ser combinado com quem avalia.

### Impacto das tecnologias novas (por confirmar)

As horas e datas acima **ainda não mudaram**. Estimativa do trabalho a mais:

| Tarefa | O que acresce | Horas a mais |
|---|---|---|
| H01 (ajuste) | Bibliotecas, extensão PostGIS e CI com PostGIS | 1 |
| H04 | WebSockets e Expo Push | 3 |
| H06 | Fornecedor de pagamento em Sandbox | 4 |
| R10 | Publicar a posição para o WebSocket | 1 |
| A06 | PostGIS e Google Maps | 2 |
| A10, A11 | OR-Tools em vez de SciPy; Pandas | 0 |

Total: Henrique 8 h, Ângela 2 h, Raquel 1 h. De 02/01 a 08/01 os três já têm 6 horas por dia, por isso estas horas só cabem com cortes nas Complementares ou com mais horas por dia. A decisão é da equipa.

## 9. Por confirmar

Usa o que está assumido, mas avisa quando a tarefa depender disto.

| Tema | O que se assume por agora |
|---|---|
| Entrada de 10% a 30% | Retirada: não está na ERS, que prevê pagamento após a conclusão (RN10) e cancelamento grátis antes da chegada (RN16) |
| Fornecedor de pagamento | Falta escolher entre AppyPay e IZI Pay e obter as credenciais de Sandbox. Até lá, registo com método e referência, confirmado manualmente |
| Google Maps | Falta a chave, a conta de facturação e confirmar a cobertura em Luanda. Até lá, PostGIS e velocidade média |
| Envio de códigos | E-mail; em testes o código aparece só no log do servidor |
| Dados para a previsão de chegada | Dados simulados, declarados como tal. O MAE obtido não prova a precisão em viagens reais |
| Zona coberta | Limite geográfico em configuração, activo para Luanda |
| Estados do pedido | 15 estados, para cobrir QR Code, orçamento, interrupção e confirmação |
| Trabalho já feito | O plano começa da estrutura inicial. Se já houver código de autenticação, a H02 encurta |
| Aplicação móvel | Fora deste plano. Falta decidir quem a faz até dia 9 |

## 10. Como trabalhar aqui

- Responde em português, de forma directa e curta.
- Cita o ID da tarefa e os requisitos que o código cumpre.
- Antes de começar uma tarefa, lê a sua secção em `docs/Tarefas <nome>.md` e confirma se as dependências estão feitas.
- Verifica o código que já existe antes de criar ficheiros. A estrutura inicial está em `feito.md`.
- Dá uma tarefa por concluída só quando o critério "Pronto quando" se verifica e o `pytest` passa.
- Se faltar uma regra de negócio, pergunta. Não inventes.
- Não mudes valores de negócio (10%, 120 segundos, 10 minutos, 7 dias) sem confirmação.
