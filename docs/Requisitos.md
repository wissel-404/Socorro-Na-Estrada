# Especificação de Requisitos do Sistema (ERS)

**HAWRAF – Socorro na Estrada**

Transcrição do documento `Requsitos.pdf`: 84 requisitos funcionais (RF), 63 regras de negócio (RN) e 25 requisitos não funcionais (RNF).

## Índice

1. [Introdução](#1-introdução)
2. [Actores do sistema](#2-actores-do-sistema)
3. [Requisitos funcionais](#3-requisitos-funcionais)
4. [Regras de negócio](#4-regras-de-negócio)
5. [Requisitos não funcionais](#5-requisitos-não-funcionais)

## 1. Introdução

Este documento reúne os requisitos funcionais, os requisitos não funcionais e as regras de negócio da plataforma HAWRAF – Socorro na Estrada. A especificação orienta a modelação, o desenvolvimento e a validação da solução.

## 2. Actores do sistema

- **Cliente/condutor:** Cria conta, regista veículos, solicita assistência, escolhe a empresa, acompanha o atendimento, aprova orçamentos, paga, avalia e apresenta reclamações ou denúncias.
- **Funcionário:** Profissional associado a uma empresa; recebe atribuições, gere disponibilidade, actualiza localização e estado, valida atendimentos, regista diagnósticos, apresenta orçamentos e conclui serviços.
- **Empresa prestadora:** Regista a empresa e documentos, gere serviços, preços e funcionários, acompanha pedidos, consulta rendimentos, gere a carteira de comissões e responde a reclamações.
- **Administrador:** Supervisiona utilizadores, empresas, documentos, serviços, pedidos, comissões, reclamações, denúncias, avaliações, relatórios e auditoria.

## 3. Requisitos funcionais

Os requisitos funcionais descrevem as operações e funcionalidades que o sistema deverá disponibilizar aos seus utilizadores e componentes internos.

### 3.1. Autenticação e gestão de contas

| Código | Requisito | Descrição |
|---|---|---|
| **RF01** | Registo de utilizadores | O sistema deve permitir o registo de clientes, empresas e funcionários, de acordo com os respectivos perfis. |
| **RF02** | Autenticação | O sistema deve permitir que os utilizadores iniciem sessão através das suas credenciais. |
| **RF03** | Gestão de sessões | O sistema deve manter a sessão do utilizador activa até que este termine a sessão, ocorra uma expiração ou seja detectado um evento de segurança. |
| **RF04** | Recuperação de palavra-passe | O sistema deve permitir a recuperação da palavra-passe através de um código de verificação enviado ao contacto registado. |
| **RF05** | Alteração de contacto | O sistema deve permitir a alteração do número de telefone mediante verificação adicional. |
| **RF06** | Gestão de perfil | O sistema deve permitir consultar e actualizar os dados pessoais ou profissionais, conforme as permissões do utilizador. |
| **RF07** | Controlo de acesso | O sistema deve disponibilizar funcionalidades e dados de acordo com o perfil e as permissões de cada utilizador. |

### 3.2. Funcionalidades do cliente

| Código | Requisito | Descrição |
|---|---|---|
| **RF08** | Gestão de veículos | O sistema deve permitir ao cliente registar, consultar, editar e remover os seus veículos. |
| **RF09** | Solicitação de assistência | O sistema deve permitir ao cliente criar pedidos de assistência rodoviária. |
| **RF10** | Selecção de problemas | O sistema deve permitir seleccionar um ou vários problemas do veículo, incluindo a opção de não saber identificar a avaria. |
| **RF11** | Diagnóstico orientativo | O sistema deve apresentar perguntas de diagnóstico adequadas ao problema indicado pelo cliente. |
| **RF12** | Confirmação da localização | O sistema deve permitir identificar a localização através do GPS ou introduzi-la manualmente. |
| **RF13** | Confirmação do pedido | O sistema deve apresentar um resumo do pedido para que o cliente confirme as informações antes de o submeter. |
| **RF14** | Consulta de prestadores | O sistema deve apresentar empresas elegíveis para prestar a assistência solicitada. |
| **RF15** | Comparação de prestadores | O sistema deve apresentar informações sobre os prestadores, incluindo preços, avaliações, distância, disponibilidade e tempo estimado de chegada. |
| **RF16** | Escolha de prestador | O sistema deve permitir ao cliente seleccionar a empresa que pretende contratar. |
| **RF17** | Alteração do pedido | O sistema deve permitir ao cliente alterar a localização ou o tipo de assistência, mediante validação da disponibilidade e actualização dos valores aplicáveis. |
| **RF18** | Consulta do estado do pedido | O sistema deve permitir ao cliente acompanhar as diferentes etapas do atendimento. |
| **RF19** | Acompanhamento geográfico | O sistema deve apresentar a localização do funcionário durante a deslocação, quando a partilha de localização estiver activa. |
| **RF20** | Consulta de orçamentos | O sistema deve permitir ao cliente visualizar os orçamentos apresentados pela empresa. |
| **RF21** | Aprovação de orçamento | O sistema deve permitir ao cliente aceitar ou rejeitar um orçamento. |
| **RF22** | Consulta do histórico | O sistema deve permitir consultar os pedidos e atendimentos anteriores. |
| **RF23** | Avaliação de serviços | O sistema deve permitir ao cliente avaliar o serviço e o funcionário após um atendimento elegível. |
| **RF24** | Reclamações | O sistema deve permitir apresentar reclamações, descrever os problemas e anexar evidências. |
| **RF25** | Denúncias | O sistema deve permitir denunciar comportamentos inadequados de funcionários ou outras situações que violem as regras da plataforma. |
| **RF26** | Cancelamento de pedidos | O sistema deve permitir solicitar o cancelamento de pedidos, respeitando as regras aplicáveis à fase do atendimento. |
| **RF27** | Consulta de pagamentos | O sistema deve permitir consultar os pagamentos efectuados e os respectivos estados. |

### 3.3. Funcionalidades do funcionário

| Código | Requisito | Descrição |
|---|---|---|
| **RF28** | Consulta de pedidos atribuídos | O sistema deve apresentar ao funcionário os pedidos que lhe foram atribuídos. |
| **RF29** | Aceitação ou rejeição | O sistema deve permitir ao funcionário aceitar ou rejeitar uma atribuição dentro do prazo definido. |
| **RF30** | Gestão de disponibilidade | O sistema deve permitir ao funcionário indicar a sua disponibilidade, respeitando as permissões da empresa. |
| **RF31** | Actualização de localização | O sistema deve permitir partilhar a localização geográfica do funcionário durante um atendimento activo. |
| **RF32** | Actualização do estado | O sistema deve permitir actualizar o estado do atendimento, de acordo com as etapas autorizadas. |
| **RF33** | Validação por QR Code | O sistema deve permitir validar o atendimento através da leitura de um QR Code associado ao pedido. |
| **RF34** | Registo de diagnóstico | O sistema deve permitir ao funcionário registar o diagnóstico efectuado presencialmente. |
| **RF35** | Elaboração de orçamento | O sistema deve permitir elaborar orçamentos personalizados, incluindo serviços, peças, quantidades, mão de obra e outros custos aplicáveis. |
| **RF36** | Actualização de orçamento | O sistema deve permitir apresentar uma nova versão do orçamento quando forem identificados trabalhos ou custos adicionais. |
| **RF37** | Registo de conclusão | O sistema deve permitir ao funcionário indicar que o serviço foi concluído e submeter os respectivos detalhes. |
| **RF38** | Consulta de histórico | O sistema deve permitir ao funcionário consultar os seus atendimentos anteriores. |

### 3.4. Funcionalidades da empresa prestadora

| Código | Requisito | Descrição |
|---|---|---|
| **RF39** | Registo empresarial | O sistema deve permitir o registo de empresas prestadoras de assistência rodoviária. |
| **RF40** | Submissão documental | O sistema deve permitir carregar os documentos necessários para a aprovação da empresa. |
| **RF41** | Gestão do perfil empresarial | O sistema deve permitir consultar e actualizar as informações da empresa. |
| **RF42** | Gestão de serviços | O sistema deve permitir criar, editar, activar e desactivar os serviços disponibilizados. |
| **RF43** | Gestão de preços | O sistema deve permitir configurar os preços fixos e as taxas aplicáveis aos serviços. |
| **RF44** | Gestão de funcionários | O sistema deve permitir adicionar, consultar, actualizar e desactivar contas de funcionários associados à empresa. |
| **RF45** | Gestão de especialidades | O sistema deve permitir associar especialidades e competências aos funcionários. |
| **RF46** | Gestão de disponibilidade | O sistema deve permitir à empresa consultar e gerir a disponibilidade dos seus funcionários. |
| **RF47** | Consulta de pedidos | O sistema deve permitir à empresa consultar os pedidos associados à sua actividade. |
| **RF48** | Gestão de atendimentos | O sistema deve permitir acompanhar os atendimentos aceites e os respectivos estados. |
| **RF49** | Gestão de orçamentos | O sistema deve permitir consultar e acompanhar os orçamentos apresentados pelos seus funcionários. |
| **RF50** | Gestão de carteira | O sistema deve permitir consultar o saldo disponível na carteira de comissões. |
| **RF51** | Carregamento de carteira | O sistema deve permitir registar carregamentos na carteira empresarial, de acordo com os mecanismos de pagamento disponibilizados. |
| **RF52** | Consulta de movimentos financeiros | O sistema deve apresentar o histórico de carregamentos, comissões, estornos e ajustes. |
| **RF53** | Consulta de rendimentos | O sistema deve permitir à empresa consultar os valores associados aos serviços realizados. |
| **RF54** | Resposta a reclamações | O sistema deve permitir à empresa consultar e responder às reclamações apresentadas pelos clientes. |
| **RF55** | Gestão de indisponibilidade | O sistema deve permitir à empresa indicar períodos de indisponibilidade temporária e respectivos motivos. |
| **RF56** | Consulta de avaliações | O sistema deve permitir consultar as avaliações recebidas pela empresa e pelos seus funcionários. |

### 3.5. Funcionalidades da administração

| Código | Requisito | Descrição |
|---|---|---|
| **RF57** | Gestão de utilizadores | O sistema deve permitir ao administrador consultar, activar, suspender e gerir contas de utilizadores. |
| **RF58** | Aprovação de empresas | O sistema deve permitir analisar os pedidos de registo das empresas e aprovar ou rejeitar a sua entrada na plataforma. |
| **RF59** | Verificação documental | O sistema deve permitir consultar documentos empresariais, verificar a validade e acompanhar os respectivos vencimentos. |
| **RF60** | Gestão de categorias | O sistema deve permitir criar, editar, activar e desactivar categorias de assistência. |
| **RF61** | Gestão de serviços | O sistema deve permitir gerir os serviços disponibilizados na plataforma. |
| **RF62** | Gestão de pedidos | O sistema deve permitir consultar e acompanhar os pedidos realizados na plataforma. |
| **RF63** | Gestão de comissões | O sistema deve permitir consultar e supervisionar as comissões cobradas às empresas. |
| **RF64** | Gestão de reclamações | O sistema deve permitir analisar reclamações, consultar evidências, registar decisões e autorizar as soluções aplicáveis. |
| **RF65** | Gestão de denúncias | O sistema deve permitir investigar denúncias e registar as medidas administrativas tomadas. |
| **RF66** | Gestão de avaliações | O sistema deve permitir acompanhar avaliações e identificar padrões de qualidade ou insatisfação. |
| **RF67** | Gestão de suspensões | O sistema deve permitir suspender ou reactivar empresas e funcionários, de acordo com as decisões administrativas. |
| **RF68** | Relatórios | O sistema deve permitir gerar relatórios sobre pedidos, empresas, funcionários, clientes, avaliações e operações financeiras. |
| **RF69** | Auditoria | O sistema deve permitir consultar o registo das operações relevantes realizadas pelos utilizadores e administradores. |

### 3.6. Funcionalidades inteligentes e geoespaciais

| Código | Requisito | Descrição |
|---|---|---|
| **RF70** | Pesquisa geoespacial | O sistema deve identificar empresas prestadoras próximas da localização do cliente, considerando a cobertura geográfica e os serviços disponíveis. |
| **RF71** | Cálculo de distância | O sistema deve calcular a distância entre a localização do cliente e a localização dos prestadores ou funcionários. |
| **RF72** | Previsão de chegada | O sistema deve utilizar um modelo de Machine Learning para estimar o tempo de chegada do funcionário ao local do atendimento. |
| **RF73** | Actualização do ETA | O sistema deve actualizar a previsão de chegada quando ocorrerem alterações relevantes na localização, percurso ou condições disponíveis. |
| **RF74** | Optimização de atribuição | O sistema deve utilizar métodos de optimização matemática para apoiar a selecção e distribuição de funcionários elegíveis, respeitando as restrições operacionais. |
| **RF75** | Classificação de alternativas | O sistema deve ordenar as alternativas apresentadas ao cliente com base nos critérios de adequação definidos, sem retirar ao cliente a decisão sobre a empresa. |

### 3.7. Pagamentos, notificações e funcionamento offline

| Código | Requisito | Descrição |
|---|---|---|
| **RF76** | Processamento de pagamentos | O sistema deve permitir registar pagamentos através dos meios disponibilizados. |
| **RF77** | Confirmação de pagamento | O sistema deve actualizar o estado da transacção mediante confirmação válida do meio de pagamento utilizado. |
| **RF78** | Gestão de pagamentos pendentes | O sistema deve permitir acompanhar transacções pendentes e verificar novamente o seu estado sem provocar cobranças duplicadas. |
| **RF79** | Cálculo de comissões | O sistema deve calcular a comissão aplicável aos serviços elegíveis realizados através da plataforma. |
| **RF80** | Notificações | O sistema deve enviar notificações aos utilizadores sobre eventos relevantes dos pedidos, contas, pagamentos e operações administrativas. |
| **RF81** | Armazenamento offline | A aplicação deve permitir armazenar localmente determinadas informações e actualizações quando não existir ligação à Internet. |
| **RF82** | Sincronização | O sistema deve sincronizar os dados locais com o servidor quando a ligação à Internet for restabelecida, evitando registos duplicados ou inconsistentes. |
| **RF83** | Gestão de QR Codes | O sistema deve gerar e validar códigos QR únicos e temporários associados aos atendimentos. |
| **RF84** | Gestão de capacidade | O sistema deve actualizar a disponibilidade dos prestadores e impedir atribuições incompatíveis com a capacidade operacional existente. |

## 4. Regras de negócio

As regras de negócio estabelecem as condições e restrições que orientam o funcionamento da plataforma.

| Código | Regra de negócio |
|---|---|
| **RN01** | Contas individuais: cada utilizador deverá possuir uma conta própria. |
| **RN02** | Sessão persistente: a sessão poderá manter-se activa até logout, expiração ou evento de segurança. |
| **RN03** | Aprovação de empresas: uma empresa só poderá receber pedidos depois de aprovada e activada. |
| **RN04** | Configuração de serviços: as empresas deverão configurar os serviços e os respectivos preços antes de os disponibilizar. |
| **RN05** | Elegibilidade dos funcionários: apenas funcionários activos, autorizados, disponíveis e habilitados poderão receber pedidos. |
| **RN06** | Escolha do prestador: o cliente escolhe a empresa; a plataforma atribui automaticamente o funcionário. |
| **RN07** | A comissão de referência será de 10% sobre o valor final dos serviços elegíveis efectivamente concluídos através da plataforma. |
| **RN08** | A empresa deverá possuir saldo suficiente na carteira de comissões para cobrir a comissão estimada do novo atendimento. |
| **RN09** | Quando o saldo não cobrir a comissão estimada, a empresa ficará impedida de receber novos pedidos. Esta restrição não deverá interromper atendimentos já activos. |
| **RN10** | Pagamento: o pagamento será realizado após a conclusão do serviço e confirmação do valor aprovado. |
| **RN11** | Validação: os atendimentos deverão utilizar mecanismos seguros de validação por QR Code. |
| **RN12** | O cliente poderá avaliar separadamente a empresa e o funcionário, numa escala de 1 a 5 estrelas, podendo acrescentar comentário e avaliar qualidade, pontualidade, comunicação e profissionalismo. |
| **RN13** | Comparação: o sistema apresentará empresas elegíveis para comparação. |
| **RN14** | O funcionário deverá aceitar ou rejeitar a atribuição no prazo máximo de 2 minutos (120 segundos). |
| **RN15** | Reatribuição: em caso de rejeição ou ausência de resposta, o sistema procurará outro funcionário elegível da mesma empresa. |
| **RN16** | O cliente poderá cancelar gratuitamente antes da chegada do funcionário, mesmo que este já tenha aceite o pedido e iniciado a deslocação. Após a chegada, poderá ser aplicada uma taxa de deslocação/cancelamento apenas se tiver sido previamente apresentada e aceite pelo cliente. |
| **RN17** | Um serviço já iniciado não poderá ser simplesmente cancelado: deverá ser interrompido mediante registo dos trabalhos realizados, materiais utilizados e valores devidos, de acordo com o orçamento aprovado e as condições previamente comunicadas. |
| **RN18** | Ausência de prestadores: se não existirem prestadores elegíveis, o sistema informará o cliente. |
| **RN19** | Aprovação de orçamento: nenhum serviço personalizado poderá começar sem aprovação do orçamento. |
| **RN20** | Alteração de orçamento: qualquer alteração de valores ou trabalhos exige nova aprovação. |
| **RN21** | Conclusão: a conclusão do serviço deverá ser registada e confirmada. |
| **RN22** | Pagamento confirmado: o sistema só poderá marcar uma transacção como paga depois de receber confirmação válida. |
| **RN23** | Histórico: todas as alterações importantes do pedido deverão ficar registadas. |
| **RN24** | Sincronização: os dados armazenados offline deverão ser sincronizados de forma controlada, evitando duplicações. |
| **RN25** | Disponibilidade: a atribuição deverá respeitar a disponibilidade do funcionário e as permissões da empresa. |
| **RN26** | Quando uma reclamação for considerada procedente, a administração poderá autorizar a reexecução do serviço ou o reembolso, conforme a natureza do problema e a análise do caso. |
| **RN27** | Indisponibilidade do funcionário: o cliente deverá ser informado sobre a indisponibilidade e eventual substituição. |
| **RN28** | Indisponibilidade da empresa: se a empresa inteira ficar indisponível, o cliente poderá escolher outro prestador, mantendo os dados do pedido. |
| **RN29** | Se o cliente não estiver no local, o funcionário deverá tentar contactá-lo e aguardar 10 minutos. Uma taxa de deslocação só poderá ser aplicada se tiver sido previamente apresentada e aceite. |
| **RN30** | Diagnóstico diferente: se o problema encontrado for diferente do indicado, o funcionário deverá actualizar o diagnóstico e apresentar novo orçamento, quando necessário. |
| **RN31** | Problemas adicionais: qualquer trabalho adicional exige comunicação e aprovação do cliente. |
| **RN32** | Desistência da reparação: o cliente poderá desistir depois de aprovar o orçamento, devendo pagar pelos trabalhos realizados e peças utilizadas ou não devolvíveis, desde que os custos sejam justificados e previamente informados. |
| **RN33** | Pagamento pendente: quando não existir confirmação do pagamento, o pedido permanecerá pendente até esclarecimento da transacção. |
| **RN34** | Confirmação do cliente: se o cliente não confirmar a conclusão, o atendimento aguardará confirmação ou intervenção administrativa. |
| **RN35** | O cliente poderá apresentar reclamação após o pagamento, no prazo de 7 dias de calendário após a conclusão do atendimento, sem prejuízo de direitos legalmente aplicáveis. |
| **RN36** | Perda de Internet do cliente: o atendimento continuará activo e as informações previamente carregadas continuarão disponíveis. |
| **RN37** | Perda de Internet do funcionário: a aplicação guardará as actualizações possíveis e sincronizará os dados quando a ligação regressar. |
| **RN38** | Suspensão de empresa: uma empresa suspensa não poderá receber novos pedidos; os atendimentos activos serão analisados pela administração. |
| **RN39** | Contas duplicadas: a plataforma deverá detectar possíveis contas fraudulentas e permitir investigação administrativa antes de medidas definitivas. |
| **RN40** | Desvio de atendimentos: os utilizadores deverão cumprir as regras da plataforma, que deverá disponibilizar mecanismos de denúncia de serviços realizados por fora. |
| **RN41** | Se o veículo já não necessitar de assistência quando o funcionário chegar, não será cobrada a reparação. Poderá ser aplicada a taxa de deslocação previamente apresentada e aceite. |
| **RN42** | Reboque inadequado: se o reboque disponível não for seguro ou adequado, deverá ser apresentada uma alternativa e novo orçamento, se necessário. |
| **RN43** | Localização manual: o cliente poderá indicar manualmente a localização quando o GPS falhar. |
| **RN44** | Incapacidade de pagamento: o sistema manterá o pagamento pendente enquanto não existir confirmação. |
| **RN45** | Avaliações negativas: avaliações negativas recorrentes poderão originar investigação administrativa. |
| **RN46** | Avaliação individual: os funcionários poderão ser avaliados individualmente, com investigação antes de eventual suspensão. |
| **RN47** | Saída de funcionário: a empresa poderá desactivar a conta de um funcionário que deixe de lhe pertencer, mantendo o histórico dos atendimentos. |
| **RN48** | Alteração de localização: a mudança de localização após o pedido exige recálculo da distância e do ETA, e aprovação de qualquer alteração de preço. |
| **RN49** | Alteração de assistência: a mudança do tipo de assistência exige verificação de capacidade, actualização de preços e aprovação de alterações. |
| **RN50** | Vários problemas: o cliente poderá solicitar assistência para mais de um problema no mesmo pedido. |
| **RN51** | Funcionários concorrentes: quando existirem vários funcionários elegíveis, o sistema seleccionará o mais adequado segundo os critérios definidos. |
| **RN52** | Qualidade e rapidez: a avaliação do funcionário será considerada na atribuição, juntamente com a distância, ETA, especialidade e disponibilidade. |
| **RN53** | Funcionários ocupados: um funcionário não deverá receber pedidos incompatíveis com os atendimentos que já estiver a executar. |
| **RN54** | Alteração de preços: os novos preços das empresas não poderão alterar retroactivamente orçamentos já aceites. |
| **RN55** | Indisponibilidade voluntária: as empresas poderão definir períodos de indisponibilidade, sem receber novos pedidos durante esses períodos. |
| **RN56** | Emergência empresarial: se uma empresa tiver de interromper temporariamente a actividade, deverá informar a plataforma e os clientes afectados. |
| **RN57** | Denúncias: o cliente poderá denunciar comportamentos inadequados, sendo garantida investigação e oportunidade de resposta às partes. |
| **RN58** | Privacidade: cada utilizador apenas poderá aceder aos dados necessários à sua função. |
| **RN59** | Localização: a partilha de localização deverá limitar-se às necessidades do atendimento. |
| **RN60** | Recuperação de conta: a recuperação e alteração de credenciais ou contactos deverá exigir mecanismos de verificação. |
| **RN61** | A plataforma deverá alertar a empresa sobre o vencimento de documentos obrigatórios com 30, 15, 7 e 1 dia de antecedência. Documentos expirados impedem a recepção de novos pedidos até à regularização e validação. |
| **RN62** | Transparência: o cliente deverá receber informações suficientes para comparar prestadores antes de escolher. |
| **RN63** | Procura elevada: a plataforma deverá actualizar a disponibilidade e evitar atribuições acima da capacidade dos prestadores. |

## 5. Requisitos não funcionais

Os requisitos não funcionais definem as condições de qualidade, segurança, desempenho, fiabilidade e utilização que a plataforma deverá cumprir. Os valores apresentados são metas iniciais de aceitação, a confirmar durante os testes.

### 5.1. Segurança

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF01** | O sistema deverá proteger as palavras-passe dos utilizadores, armazenando-as através de mecanismos seguros de hash. | Nenhuma palavra-passe deverá ser armazenada em texto simples. |
| **RNF02** | O sistema deverá garantir que cada utilizador aceda apenas às funcionalidades e informações autorizadas para o seu perfil. | 100% dos testes de acesso não autorizado deverão ser bloqueados. |
| **RNF03** | O sistema deverá proteger as sessões dos utilizadores contra acessos indevidos. | As sessões deverão ser encerradas após o término da validade ou mediante solicitação de saída. |
| **RNF04** | A comunicação entre a aplicação e o servidor deverá ser protegida contra a exposição de informações durante a transmissão. | Todas as comunicações em produção deverão utilizar HTTPS. |

### 5.2. Desempenho

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF05** | O sistema deverá apresentar um tempo de resposta adequado nas operações comuns. | Pelo menos 95% das operações comuns deverão ser concluídas em até 2 segundos, em condições normais de utilização. |
| **RNF06** | A pesquisa de prestadores de serviços deverá apresentar resultados num período reduzido. | Os resultados deverão ser apresentados em até 3 segundos, em condições normais de utilização. |
| **RNF07** | A actualização do estado de uma solicitação deverá ocorrer de forma rápida. | As actualizações deverão ser disponibilizadas aos utilizadores em até 5 segundos, quando existir ligação à Internet. |
| **RNF08** | O sistema deverá suportar vários utilizadores em simultâneo sem comprometer significativamente o seu desempenho. | Deverá suportar, no mínimo, 100 utilizadores simultâneos nos testes de carga definidos para o projecto. |

### 5.3. Disponibilidade e fiabilidade

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF09** | A plataforma deverá apresentar um nível adequado de disponibilidade para os seus utilizadores. | Deverá alcançar uma disponibilidade mensal mínima de 99%, excluindo manutenções previamente comunicadas. |
| **RNF10** | O sistema deverá recuperar de falhas técnicas sem comprometer indevidamente os dados e as operações em curso. | Após uma falha simulada, deverá recuperar os serviços essenciais num período máximo de 4 horas. |
| **RNF11** | O sistema deverá evitar a duplicação de operações financeiras e de solicitações durante falhas de comunicação ou repetição de pedidos. | Os testes deverão confirmar que uma mesma operação não é processada mais de uma vez. |

### 5.4. Usabilidade e acessibilidade

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF12** | A interface deverá ser intuitiva e permitir que os utilizadores realizem as principais operações sem conhecimentos técnicos avançados. | Pelo menos 80% dos participantes nos testes de usabilidade deverão concluir as tarefas principais sem assistência. |
| **RNF13** | A aplicação deverá apresentar informações de forma clara, com textos legíveis e elementos de navegação facilmente identificáveis. | Os principais ecrãs deverão ser avaliados em testes de usabilidade, sem erros críticos de navegação. |

### 5.5. Compatibilidade

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF14** | A aplicação móvel deverá funcionar em dispositivos com sistema operativo Android compatíveis com a versão mínima definida para o projecto. | As funcionalidades principais deverão ser testadas em, pelo menos, três dispositivos Android compatíveis. |

### 5.6. Privacidade e protecção de dados

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF15** | O sistema deverá recolher e utilizar apenas os dados pessoais necessários para a prestação dos serviços. | Os formulários e processos deverão ser revistos para identificar e eliminar a recolha de dados desnecessários. |
| **RNF16** | A localização dos clientes e prestadores deverá ser utilizada apenas para as finalidades relacionadas com a prestação do serviço. | O acesso aos dados de localização deverá respeitar as permissões e os perfis autorizados. |

### 5.7. Qualidade dos modelos inteligentes

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF17** | O modelo de Machine Learning utilizado para prever o tempo de chegada do prestador deverá apresentar um nível de precisão adequado. | A meta inicial será obter um erro absoluto médio (MAE) igual ou inferior a 5 minutos, avaliado com dados de teste que não tenham sido utilizados no treino. Caso a meta não seja atingida, o resultado deverá ser documentado e o modelo ajustado. |
| **RNF18** | O mecanismo de optimização matemática deverá apresentar uma solução de atribuição de prestadores num período adequado. | Deverá gerar uma solução em até 5 segundos para cenários de teste com até 100 funcionários candidatos e as respectivas restrições. |

### 5.8. Funcionamento offline e sincronização

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF19** | A aplicação deverá permitir o acesso a determinadas informações previamente armazenadas, mesmo sem ligação à Internet. | Os dados locais definidos como disponíveis offline deverão poder ser consultados sem ligação à rede. Quando a ligação for restabelecida, os dados pendentes deverão ser sincronizados em até 60 segundos, em condições normais. |

### 5.9. Integridade dos dados

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF20** | O sistema deverá garantir a consistência dos valores monetários apresentados e processados. | Os cálculos de preços, pagamentos e comissões deverão manter a precisão de duas casas decimais, sem erros de arredondamento indevidos. |

### 5.10. Cópias de segurança e recuperação

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF21** | O sistema deverá realizar cópias de segurança periódicas dos dados armazenados. | Deverá ser realizada, pelo menos, uma cópia de segurança por dia, permitindo recuperar os dados com uma perda máxima correspondente às últimas 24 horas. |

### 5.11. Manutenção e monitorização

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF22** | O sistema deverá apresentar uma estrutura que facilite a manutenção e a correcção de erros. | Os módulos deverão possuir responsabilidades identificáveis e documentação técnica actualizada. |
| **RNF23** | O sistema deverá registar eventos e erros relevantes para facilitar a monitorização e a identificação de falhas. | Os registos deverão permitir identificar a ocorrência, a data e a origem do erro, sem expor palavras-passe ou outros dados sensíveis. |

### 5.12. Precisão geoespacial

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF24** | O sistema deverá apresentar uma precisão adequada na identificação da localização dos utilizadores e prestadores. | Em testes realizados em condições de céu aberto, pelo menos 90% das medições deverão apresentar um desvio igual ou inferior a 50 metros. Deverá existir uma alternativa de introdução manual da localização. |

### 5.13. Localização e configuração regional

| Código | Requisito não funcional | Critério de verificação |
|---|---|---|
| **RNF25** | A plataforma deverá apresentar informações de acordo com o contexto regional de utilização em Angola. | A interface deverá utilizar a língua portuguesa, apresentar valores monetários em kwanzas (Kz) e respeitar o formato de data e hora definido para a região. |
