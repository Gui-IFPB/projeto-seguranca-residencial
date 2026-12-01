# Projeto de Redes Convergentes — Segurança Residencial Inteligente

Pacote de trabalho da equipe **Guilherme Manoel** e **Mihael Reinaldo**.

## Arquivos

- `relatorio.md`: texto-base para revisar, entregar e transcrever nos campos do GPSC.
- `apresentacao.html`: slides locais; use as setas do teclado ou clique nos botões.
- `demo.html`: demonstração local da lógica, histórico no navegador e fala TTS, quando suportada.
- `planta.svg`: planta esquemática com dispositivos, zonas, energia e rede.
- `docker-compose.yml` e pastas `nodered/`, `worker/`, `homeassistant/`, `mosquitto/`: protótipo opcional com MQTT, Node-RED, Home Assistant e MySQL.

**Validação integrada:** em 30/11/2026, com Docker Engine 29.1.3, Compose 2.40.3, Node-RED 4.1.4, Mosquitto 2.1.2 e MySQL 8.4.13, foram executados os dois Injects do Node-RED. Os resultados apareceram no Debug e no MySQL: portão → `dissuadir_e_notificar`; animal/folhagem → `registrar_e_monitorar`, sem ação de alarme. Isso valida apenas o fluxo de eventos simulados no Compose; não valida sensores, vídeo, TTS Docker, sirene/luz físicas, notificações externas, latência ou autonomia do UPS.

## Demonstração rápida, sem instalar ferramentas

1. Abra `demo.html` no navegador.
2. Acione **Animal/folhagem**: o evento deve ser registrado, sem alarme.
3. Acione **Tentativa no portão**: deve aparecer a sequência de dissuasão e o TTS, se disponível.
4. Mostre o histórico e o JSON do evento.

Essa página é uma **simulação de interface**: usa o sintetizador de voz do navegador e salva o histórico no armazenamento local do navegador. Não se conecta a MQTT, Home Assistant nem MySQL. Não apresentem essa página como se esses serviços tivessem sido executados.

## Protótipo integrado opcional (requer Docker Desktop ou Docker Engine + Compose)

1. Requer Docker Engine/Desktop com Docker Compose v2. Se `.env` ainda não existir, copie `.env.example` para `.env` e substitua os dois valores de exemplo por senhas locais fortes. Se já existir, preserve-o. Não compartilhe nem entregue `.env`.
2. No terminal, dentro desta pasta, execute `docker compose up --build -d` e confira os serviços com `docker compose ps`. Se algum serviço não iniciar, consulte `docker compose logs --tail=100 db mosquitto nodered worker`.
3. Abra `http://localhost:1880`. Aguarde o Node-RED conectar ao broker; se solicitado, clique **Deploy**. No fluxo **Seguranca residencial - demo**, acione o botão à esquerda de `SIMULAR animal / folhagem` e depois `SIMULAR tentativa no portao`.
4. No painel Debug do Node-RED, confirme que o evento de animal/folhagem resulta em `registrar_e_monitorar`, com ação `registrar`, e que o evento de portão resulta em `dissuadir_e_notificar`. Essas mensagens são intenções simuladas; nenhum equipamento é acionado. A validação de 30/11/2026 observou os dois resultados no Debug e no MySQL.
5. Consulte os últimos eventos no MySQL:

   `docker compose exec db mysql -udemo -p seguranca -e "SELECT event_id, occurred_at, zone, classification, decision, actions, notification_status FROM events ORDER BY created_at DESC LIMIT 10;"`

   O cliente solicitará `MYSQL_PASSWORD` de `.env`. Cada acionamento gera um novo `event_id`; confirme uma linha para cada evento enviado. No ensaio de 30/11/2026, `animal_ou_folhagem` resultou em `registrar_e_monitorar` e `["registrar"]`; `suspeito` resultou em `dissuadir_e_notificar` e nas intenções de luz, sirene, TTS e notificação. O status foi `nao_integrada_no_prototipo`; nenhuma notificação foi enviada.
6. Home Assistant em `http://localhost:8123` é opcional para esse teste e não faz parte do fluxo de eventos do Node-RED. A configuração contém apenas `default_config`; adicionar MQTT pela interface não integra sensores nem liga automações ao protótipo.
7. Para parar preservando o banco: `docker compose down`. **Não use `docker compose down -v`** se quiser manter o histórico; `-v` remove os volumes persistentes.

O caminho de demonstração é **Node-RED Inject → MQTT `casa/eventos` → worker → MySQL e MQTT `casa/acoes` → Debug do Node-RED**. Os JSONs do fluxo são eventos pré-montados; o protótipo não implementa a janela de correlação de 30 s. Ele não usa sensores reais, Home Assistant, NVR ou vídeo, não aciona sirene/luz física, não sintetiza TTS e não envia notificações externas.

As portas publicadas ficam em `localhost`; o broker permite conexão anônima somente na rede isolada do Compose. Isso é uma configuração didática, não de produção. Não exponha portas, não use essas configurações em uma residência real e não coloque senhas reais no material da disciplina.

## Testes locais sem Docker

O teste unitário da regra de decisão não precisa instalar as dependências MQTT/MySQL:

`python3 -m unittest discover -s worker -p "test_*.py"`

Ele verifica os casos de animal/folhagem, sinais repetidos e dois sinais distintos. **Não** testa broker, contêineres ou persistência MySQL. Para validar o fluxo integrado, execute os passos Docker acima em um computador com Docker; confira tanto Debug quanto a consulta SQL.

## Limites e conferências antes da entrega

- O fluxo Docker com eventos simulados foi validado em 30/11/2026; não foram testados sensores, Home Assistant no fluxo, NVR, TTS Docker, sirene/luz, notificação, latência, falha WAN, UPS ou medições de armazenamento. Registrem resultados desses itens somente após testes reais.
- A planta é esquemática; confirmem dimensões, portas e a posição real das árvores.
- A lista de custos usa faixas preliminares e links de busca de mercado, não cotações confirmadas. Atualizem preços, fornecedor e data da consulta no relatório e na apresentação.
- O cronograma registrado no enunciado é entrega do projeto completo em **01/12/2026** e apresentação individual do diferencial em **11/12/2026**; confirmem com o professor se datas e formato permanecem válidos.
- O GPSC requer acesso da equipe. Não compartilhem senha aqui; usem o relatório para preencher o sistema.
