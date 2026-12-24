# Helper do Slack

`transport.py` e `Login.qml` vêm do omaslack (Apache-2.0, ver LICENSE e NOTICE) e foram modificados:
- nome próprio (`bloody-chat`) em config, cache, runtime e keyring; User-Agent em `BLOODY_CHAT_UA`
- `call` só repete após falha de rede com `"read": true`; sem isso devolve `uncertain: true`, porque a escrita pode ter chegado ao Slack
- `cancel` também vale para `download`: fecha o socket, apaga o arquivo parcial e responde `cancelled: true`
- `download` nunca guarda um arquivo cortado: confere o `content-length`, o último pedaço de um corpo `chunked` ou, sem os dois, o `size` do pedido; tenta três vezes e responde `cut`
- surrogate solto não perde mais a resposta
- `op` desconhecida recebe erro

Contrato completo: `docs/features/slack-core.md`.
