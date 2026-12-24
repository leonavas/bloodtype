# Plano e estado

Retomada: leia PRODUCT.md, DESIGN.md, este arquivo e depois só os docs da fatia atual.

## Onda 0: reconhecimento (em andamento)
- [x] docs/features/whatsapp.md (690 linhas) e whatsapp-bridge.md (42 comandos)
- [x] helpers/whatsapp: bridge copiado do omawhats 0.3.9
- [ ] helpers/demo: bridge e transport falsos, com dados inventados
- [x] docs/features/slack.md (1112 linhas)
- [x] docs/features/slack-core.md (101 métodos, 55 eventos)
- [ ] docs/blood/cookbook.md e capabilities.md (spike/)
- [x] PRODUCT.md e DESIGN.md v1

- [x] helpers/slack: transport e login próprios, testados offline

## Matriz
`docs/features/status.tsv` liga cada linha dos inventários a uma fatia. `tools/matrix.py report|list|set`. Uma fatia fecha quando não sobra `todo` nem `done`, só `ok` (validado no demo) ou `na` com nota.

## Próximo
1. Contrato de módulos em Blood, a partir do cookbook.
2. F00-base sozinha. Depois fatias em paralelo, cada agente com seus arquivos.

## Decisões
- Defeitos do omaslack que corrigimos: aba Arquivadas do Later vazia, "Convidar pessoas" que ignora o workspace escolhido, menção a grupo que mostra o id cru.
- Barra: plugin QML mínimo que conversa com o app, porque a barra do Omarchy é Quickshell.
- WhatsApp: compilar o bridge uma vez e rodar o binário direto, um processo por conta, com trava por diretório. Chave de tudo: (conta, conversa, mensagem). Ao tocar áudio em uma conta, parar as outras.
- Defeitos do omawhats que corrigimos em vez de copiar: busca sem teclado, clique na waveform que não busca a posição, favoritas do painel sem filtro por conversa, atalhos fora da lista de atalhos. O resto de "Behaviors to decide on" fica igual ao original.
- helpers/slack: cópia do transport.py e Login.qml com nome próprio (não divide keyring nem cache com o omaslack). Um processo por workspace, mais um para keyring e login.
- Não portar como está (ver slack-core.md): merge de histórico (usar lista de spans por conversa), retry automático em escrita (duplica envio; usar uma fila por conversa ou thread), esquemas de link sem filtro, renovação de workspace expirado.
- Ctrl+K e lista colapsável são fatias próprias, com meta de desempenho medida (pedido do dono).
- Helpers de rede ficam em Go e Python: o TLS do Blood é pré-alfa sem auditoria, e o protocolo do WhatsApp depende do whatsmeow.
- Desenvolvimento e verificação visual só com dados demo. Nenhum agente usa contas reais.
- Sessões dos apps atuais não são tocadas; o login no app novo é separado.
