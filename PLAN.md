# Plano e estado

Retomada: leia PRODUCT.md, DESIGN.md, este arquivo e depois só os docs da fatia atual.

## Onda 0: reconhecimento (em andamento)
- [x] docs/features/whatsapp.md (690 linhas) e whatsapp-bridge.md (42 comandos)
- [x] helpers/whatsapp: bridge copiado do omawhats 0.3.9
- [ ] helpers/demo: bridge e transport falsos, com dados inventados
- [ ] docs/features/slack.md
- [x] docs/features/slack-core.md (101 métodos, 55 eventos)
- [ ] docs/blood/cookbook.md e capabilities.md (spike/)
- [x] PRODUCT.md e DESIGN.md v1

- [x] helpers/slack: transport e login próprios, testados offline

## Próximo
Matriz unificada (docs/features/matrix.md) com cada W-xxx e S-xxx ligado a uma fatia, depois contrato de módulos e fatias.

## Decisões
- WhatsApp: compilar o bridge uma vez e rodar o binário direto, um processo por conta, com trava por diretório. Chave de tudo: (conta, conversa, mensagem). Ao tocar áudio em uma conta, parar as outras.
- Defeitos do omawhats que corrigimos em vez de copiar: busca sem teclado, clique na waveform que não busca a posição, favoritas do painel sem filtro por conversa, atalhos fora da lista de atalhos. O resto de "Behaviors to decide on" fica igual ao original.
- helpers/slack: cópia do transport.py e Login.qml com nome próprio (não divide keyring nem cache com o omaslack). Um processo por workspace, mais um para keyring e login.
- Não portar como está (ver slack-core.md): merge de histórico (usar lista de spans por conversa), retry automático em escrita (duplica envio; usar uma fila por conversa ou thread), esquemas de link sem filtro, renovação de workspace expirado.
- Ctrl+K e lista colapsável são fatias próprias, com meta de desempenho medida (pedido do dono).
- Helpers de rede ficam em Go e Python: o TLS do Blood é pré-alfa sem auditoria, e o protocolo do WhatsApp depende do whatsmeow.
- Desenvolvimento e verificação visual só com dados demo. Nenhum agente usa contas reais.
- Sessões dos apps atuais não são tocadas; o login no app novo é separado.
