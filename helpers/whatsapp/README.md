# Helper do WhatsApp

`bridge/` vem do omawhats 0.3.9 (commit 236c981, ver LICENSE e NOTICE), com uma mudança nossa (abaixo). Um processo por conta, cada um com seu diretório de dados e de cache. Contrato: `docs/features/whatsapp-bridge.md`.

O omawhats tinha uma mudança não commitada em `content.go` (pular a cópia duplicada de mídia HD). Trazer quando for commitada lá.

Mudança nossa, em `main.go` e `pair.go`: o estado `refused` com `why` (`clock`, `outdated`, `banned`) e `until`, que o omawhats só deixava no log. Funções `refused` e `clockRefused`, os eventos `ClientOutdated` e `TemporaryBan`, o `AutoReconnectHook`, e a saída do pareamento quando o cliente é antigo. Conferida com `gofmt` e `go vet` sem rede, contra a versão do whatsmeow do `go.mod`; ainda não rodou contra o WhatsApp.
