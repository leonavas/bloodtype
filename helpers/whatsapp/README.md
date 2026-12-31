# WhatsApp

A rede do WhatsApp é o [rustzap](https://github.com/leonavas/rustzap) 0.2.0, port em Rust do [whatsmeow](https://github.com/tulir/whatsmeow), sob a MPL-2.0 (ver NOTICE). É um programa à parte: não há código dele aqui.

- **Instalação:** `FETCH`, em `pkg/wa/hub.blood`, baixa o binário da release para `~/.local/share/bloody-chat/bin/rustzap-<versão>` na primeira conta e confere o sha256. Log em `bin/install.log`. Também apaga o binário do bridge Go e o cache do Go.
- **Nova versão:** trocar `RUSTZAP` e as duas somas em `FETCH`, com os `.sha256` da release, e a versão neste arquivo, no NOTICE e no README da raiz.
- **Início:** `rustzap --mode=omawhats --live <data> <cache>`, um processo por conta. O perfil `desktop` tem outras regras (admissão de comandos, `send_result`, 128 MiB, mensagens apagadas).
- **Contrato:** `docs/features/whatsapp-bridge.md`.

## Contas do bridge Go

No primeiro início com um `session.db` do Go, o rustzap copia os bancos para `<data>/before-rustzap/`, importa o aparelho e conecta sem QR code. Ainda não rodou com uma conta real daqui.

| Erro | O que o app faz |
|---|---|
| `account_busy` | "Outro app está usando esta conta" |
| `import_halted` | "A sessão antiga não foi trazida", com Tentar de novo |
| `import_failed`, `import_refused` | aviso, e volta ao QR code com o histórico |

## Pendências no rustzap

- **`refused`:** a 0.2.0 não emite `{"t":"state","state":"refused","why":"clock|outdated|banned","until":...}`. Banimento e versão antiga chegam como `error` `connect`, e o app mostra "Sem conexão, tentando de novo". O rustzap não tenta de novo nesses casos, e o app também não reinicia o processo, para não insistir com a conta banida: só reabrir o app tenta outra vez. As telas de `refused` já existem e voltam quando o rustzap mandar o evento.
- **Versão antiga durante o QR code:** pelo código da 0.2.0, o rustzap repete o pareamento a cada meio segundo, com um erro por volta.
