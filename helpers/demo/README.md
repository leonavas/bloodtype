# Demo: Slack e WhatsApp falsos

Dois processos que falam os mesmos protocolos de `helpers/slack/transport.py` e do rustzap (WhatsApp), com pessoas inventadas. Python 3 puro. Nada sai para a rede: um audit hook barra qualquer conexão.

## Rodar

```sh
python3 -u -I helpers/demo/whatsapp.py --account personal <dados> <cache>   # Marina Duarte
python3 -u -I helpers/demo/whatsapp.py --account work     <dados> <cache>   # Estúdio Lume
python3 -u -I helpers/demo/slack.py                                         # Acme e Side Projects
python3 helpers/demo/login.py -- <perfil> <times> <idioma> <workspace> <cache> <ua> <desafio>
```

- **Conta do WhatsApp**: `--account`, senão o arquivo `<dados>/demo-account`, senão `work`/`trabalho` no caminho, senão `personal`.
- **Workspace do Slack**: o token de `creds` decide: `xoxc-demo-T0DEMO` ou `xoxc-demo-T0SIDE`, com um cookie que comece por `xoxd-`. O chaveiro falso já tem os dois; `--signed-out` começa vazio.
- **Arquivos do app**: o nome das pastas é `BLOODY_CHAT_APP`, por padrão `bloody-chat-demo`, para não tocar na configuração real. O app deve usar o mesmo nome no modo demo.
- `slack.py --print accounts` e `--print settings` mostram um `accounts.json` e um `settings.json` com rascunhos.

## Opções

Cada opção também é uma variável `BLOODY_DEMO_<NOME>`.

| Opção | Efeito |
|---|---|
| `--script ARQ` | roteiro; pode repetir. Procura também em `scripts/` |
| `--clock EPOCH` | relógio fixo: só o `at` do roteiro o move |
| `--seed N` | muda ids e sorteios |
| `--speed N` | multiplica o tempo; `0` faz tudo na hora |
| `--latency MS` | espera média da rede (40) |
| `--bulk-chats`, `--bulk-messages`, `--bulk-people` | volume; as mensagens ficam na primeira conversa |
| `--cast dexter` | outro elenco (`dexter.py`): as pessoas e conversas dos prints do README |
| `--auto-reply` | a outra pessoa responde |
| WhatsApp: `--pairing`, `--pair-after S`, `--qr-codes N` | começa no QR; `-1` nunca pareia |
| WhatsApp: `--install`, `--install-fail arch\|download\|checksum` | eventos do download do rustzap |
| Slack: `--team T0DEMO\|T0SIDE` | ignora o token |
| `BLOODY_DEMO_LOGIN_WAIT`, `BLOODY_DEMO_LOGIN_CANCEL` | espera e cancelamento do `login.py` |

Saída igual entre execuções (para screenshots): mesma `--seed`, mesmo `--clock` e mesmos caminhos. Com `--speed 0` a ordem também não depende da máquina.

## Roteiro

Uma linha JSON por passo; `#` comenta. `at` são segundos depois de `ready` (WhatsApp) ou do primeiro `hello` (Slack); com `"when": "start"`, depois do início. `"account"` ou `"team"` limita o passo.

- **WhatsApp**: `message burst edit delete removed expire react vote typing presence status notice call chat read_elsewhere clear avatar me sync offline online replaced logged_out pair error fail slow drop lose_media emit exit`. `chat`, `from` e `who` aceitam o apelido de `wa_data.py`, o JID ou o nome do grupo. `id` aceita `last`, `last_mine` ou um id.
- **Slack**: `message burst edit delete react typing presence status dnd read_elsewhere disconnect goodbye expire event emit fail slow drop exit`. `{"do": "event", "type": "<tipo>"}` cria qualquer evento do socket; os outros campos trocam os do exemplo.
- **Falhas**: `fail` com `cmd` (WhatsApp) ou `method`/`op` (Slack), `times` e, no Slack, `mode` = `error`, `network`, `ratelimited` ou `http`. `slow` usa `ms`; `drop` não responde.

Exemplos em `scripts/`.

## Conferir e regerar

```sh
python3 helpers/demo/check.py              # ou: whatsapp, slack, rest
python3 helpers/demo/gen_media.py          # magick, ffmpeg, rsvg-convert
python3 helpers/demo/gen_dexter.py         # media/dexter
node helpers/demo/gen_slack_fixtures.mjs   # lê ../omaslack/lib/Demo.js
```

`check.py` lê as tabelas de `docs/features/` e exige resposta com a forma certa para cada comando, método e evento.

## O que não é igual ao real

- O player do WhatsApp só conta o tempo: não há som. `notify` só escreve no stderr. O QR não é legível por um telefone.
- `stream` do Slack abre um servidor em `127.0.0.1`, como o real.
- Emojis padrão são desenhados com `magick` e a fonte Noto; sem eles, `http 404`.
