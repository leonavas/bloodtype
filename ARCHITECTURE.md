# Arquitetura

## Fluxo
```
helpers (rustzap, Python) --JSON lines--> adapter --model.Event--> store --> views (draw puro)
views --Msg--> app.on --model.Command--> adapter --JSON lines--> helper
```
A UI nunca lê JSON de rede e nunca pergunta "é Slack?" para decidir função: pergunta `caps`. A rede só decide forma do portrait, selo e estilo da conversa (balão ou linha).

## Pacotes
| Pacote | Dono de | Pode depender de |
|---|---|---|
| pkg/ui, pkg/abi | cópia do Blood v0.0.28 com patches; mudanças só via patches/ | - |
| pkg/native | shim C: processos, watch, instância única | - |
| pkg/rich, pkg/feed | texto misto; lista de conversa | ui |
| pkg/omarchy | paleta, fonte, pasta do tema | ui |
| pkg/model | tipos e nada mais: Account, Chat, Person, Message, conteúdo, Caps, Event, Command, chaves | - |
| pkg/store | estado em memória, redutor de Event, seletores (inbox, badges, busca local), sem IO | model |
| pkg/wa | baixa o rustzap (versão e sha256 fixos em hub.blood), um processo por conta, e adapta os eventos | model, native |
| pkg/composer | campo de mensagem das duas redes: editor, autocomplete, painel de emoji e figurinhas, anexos, gravação | kit, rich, slacktext, model |
| pkg/slacktext | formatação do WhatsApp nos dois sentidos; mrkdwn, rich_text, Block Kit e anexos para model; composer para rich_text; tabela de emoji. Puro | model |
| pkg/slack | adapter do transport: contas, API, socket, envio, arquivos | model, native, slacktext |
| pkg/kit | tokens de tema, ícones, portrait, botão, menu, modal, tooltip, campo, toast, scroll, motion | ui, rich, omarchy |
| app | main, shell, uma pasta por view (Ctrl+K em app/palette), i18n, configurações | todos |
| helpers/ | processos de rede do Slack e os falsos de demo. O do WhatsApp é o [rustzap](https://github.com/leonavas/rustzap) (MPL-2.0), baixado na primeira conta | - |

## Regras de dados
- Chave de conversa: (conta, id nativo). Chave de mensagem: (conversa, id nativo). Nunca só o id nativo.
- Conteúdo de mensagem é uma lista de blocos tipados, comum às duas redes. O que só uma rede tem é uma variante a mais, não um campo solto em JSON.
- Texto é `Rich` > `Para` > `Span` (plano: vizinhos com o mesmo `link` são um link). Offsets em bytes UTF-8; a conversão de UTF-16 fica no adapter.
- Histórico por conversa é uma lista de spans contíguos, para buraco nunca parecer histórico completo.
- Envio otimista: id local, estados pendente, enviado, entregue, lido, falhou. Escrita com resposta perdida vira "incerto" e não repete sozinha.
- Uma fila de envio por conversa ou thread.
- Todo dado da rede tem limite de tamanho e profundidade no adapter. Link só abre http, https, mailto e tel.
- Credencial nunca entra em log, argv, estado da UI nem pacote que não seja o adapter.

## Contrato do store
- Todo comando termina com exatamente um Done, Reply ou Problem. Em envio, `Sent` vem antes de `Done`.
- `Problem.Unknown` em envio vira "incerto"; os outros tipos viram "falhou". Outras mudanças otimistas voltam atrás, menos `Read`.
- `fresh: true` só para mensagem escrita agora. `Page.range` é exato.
- A fila de envio é do adapter. A view só muda o estado por `issue` ou `go`, e abre conversa com `go` e depois `issue(.Open)`.
- `edits_since` igual a `.None` pede para refazer o feed. Um só timer, em `next_deadline`.
- Estrela do Slack é `favorite`, não fixa no topo do inbox.

## Regras de UI
- `draw` puro; efeito só no laço ou em `on`.
- Cada view é um módulo com State, Msg, draw e on próprios. O app só embrulha as mensagens.
- Cor, raio, espaço, fonte e duração só de `kit.Theme`. Nenhum hex fora de pkg/kit e pkg/omarchy.
- Todo texto de tela passa pelo i18n, em pt-BR e en.
- Linha de lista usa `row_rev`; rev inclui tema, hover e seleção.
- Parado custa zero CPU.

## Demo
`bloody --demo` usa helpers/demo e pastas temporárias, e nunca toca em config, cache ou keyring reais. `--script` roda sem janela e tira PNG (ver docs/blood/cookbook.md).

## Dados do app
`$XDG_CONFIG_HOME/bloody-chat` (contas sem segredo, preferências), `$XDG_DATA_HOME/bloody-chat/wa/<conta>`, `$XDG_CACHE_HOME/bloody-chat/<rede>/<conta>`, `$XDG_RUNTIME_DIR/bloody-chat` (socket, perfil do login). As pastas e o keyring mantêm o nome antigo, `bloody-chat`, para não perder as contas.

## Trabalho em paralelo
- Cada fatia trabalha em `git worktree` próprio, em `/work/bloody-wt/<fatia>`, no branch `slice/<fatia>`, e commita lá em passos pequenos. Só o coordenador junta na `main` e altera PLAN.md.
- Cada agente só escreve nas pastas da sua fatia. Mudança em pacote de outro dono é pedida, não feita.
- O agente marca `tools/matrix.py set done` nas linhas que fez; `ok` só depois da validação do coordenador.
- Verificações independentes rodam ao mesmo tempo, e cada script de checagem termina em cerca de um minuto.
- `blood check` não pega tudo: rode também um `build`.
