# Views

Como uma view entra no app, o que ela recebe e como pede coisas. Exemplo completo, que compila: `app/sample/sample.blood`.

## Onde cada coisa fica
| Pasta | O que é |
|---|---|
| `app/main.blood` | a janela, a moldura das colunas, os atalhos globais e quem executa os pedidos (`State.run`) |
| `app/views.blood` | registro: estado, mensagens e camadas de todas as views |
| `app/base/ask.blood` | `View`, `Place`, `Ask`, `Heard` |
| `app/base/ctx.blood` | `Ctx`: tema, idioma, relógio, fotos, janela, configurações |
| `app/base/who.blood` | do store para `kit.Who`: `person`, `author`, `chat`, `presence_of`, `title`, `typing`, `picture` |
| `app/base/lang.blood` | idioma, datas, tamanhos, telefone |
| `app/net` | adapters, relógio do store, destino de cada comando. View nunca chama |
| `app/inbox`, `rail`, `footer`, `pages`, `chat`, `content`, `write`, `profile`, `palette`, `dialogs`, `viewer`, `login`, `prefs`, `system`, `bar` | uma view cada, já registrada |

Quase todo trabalho cabe na pasta da view. As pastas acima já estão ligadas, mesmo as que hoje só têm o esqueleto.

## Contrato de uma view
```blood
pub enum Show { .. }        // o que os outros podem abrir
pub enum Msg { .. }
pub struct State { .. }     // só o que é da tela; dado da rede fica no store

pub fn open(s: State) -> bool
pub fn shut(mut s: State)
pub fn show(mut s: State, move x: Show, st: store.Store, c: bloody.base.Ctx, mut out: Vec<bloody.base.Ask>)
pub fn on(mut s: State, move m: Msg, st: store.Store, c: bloody.base.Ctx, mut out: Vec<bloody.base.Ask>)
pub fn heard(mut s: State, move h: bloody.base.Heard, st: store.Store, c: bloody.base.Ctx, mut out: Vec<bloody.base.Ask>)
pub fn due(s: State) -> u64
pub fn draw(s: State, st: store.Store, c: bloody.base.Ctx, w: f32, mut v: ui.View<Msg>)
pub fn layer(s: State, st: store.Store, c: bloody.base.Ctx, mut v: ui.View<Msg>)
```
- `draw` e `layer` são puros. `on`, `show` e `heard` mudam só o próprio `State` e põem pedidos em `out`.
- `draw` pinta no espaço da view. `layer` pinta sobre a janela toda: menu, modal, cartão, e atalhos que valem com a view aberta (`v.key`).
- `due`: o instante, em ns do relógio de `ui.WindowHost.now_ns`, em que `heard(.Due)` deve vir. 0 para nunca. Não crie timer próprio.
- Nem toda view tem todas as funções: veja a chamada em `views.blood`.

### View nova
1. Pasta em `app/`, com o contrato acima.
2. Nome em `View` (`ask.blood`), se ela recebe resposta.
3. Uma linha em cada lugar de `views.blood`: `V`, `Views`, `on`, `heard`, `TIMED`, `due_of`, `layers`, e `over` se ela cobre as colunas e segura o teclado.
4. Se outros a abrem: um `Ask` e a linha dele em `State.run`.

Faça essa parte em um commit só dela, com o título `Seam: ...`.

## Pedidos (`Ask`)
| Quero | Pedido |
|---|---|
| Mandar um comando | `.Do { account, command }`; um problema vira toast |
| Mandar e receber a resposta | `.Want { from: .MinhaView, tag, account, command }`; volta em `heard(.Answer { tag, outcome })`. `tag` maior que 0. `.Progress` pode vir antes do fim |
| Abrir conversa, ir a uma mensagem, abrir thread | `.Open(chat)`, `.Jump(msg)`, `.Thread(place)` |
| Painel da direita | `.Pane(show)` com `bloody.profile.Show`; `.ClosePane`. Pedir o que já está aberto fecha |
| Diálogo | `.Dialog(show)` com `bloody.dialogs.Show`. Sim ou não: `.Dialog(.Confirm { .., asks })`; `asks` roda no sim |
| Escrever | `.Write { place, show }` com `bloody.write.Show` (Reply, Edit, Files, Insert, Text). O foco é `.Focus(bloody.write.tag(place))`. Uma área de texto num formulário é `composer.Area` |
| Mídia em tela cheia | `.Look(show)` com `bloody.viewer.Show` |
| Ctrl+K com palavras | `.Find(texto)` |
| Contas | `.AddAccount`, `.SignIn(conta)`, `.Accounts(conta?)`, `.Begin(..)`, `.Forget { .. }`, `.BringBack(chave)`, `.AccountMenu { account, at }`, `.NameAccount { .. }`, `.MoveAccount { .. }` |
| Trocar conta ou lugar | `.Go { account, place }`; `account: .None` é o inbox de todas |
| Configurações | ler em `c.set`; mudar uma cópia e pedir `.Settle(cópia)`. Abrir: `.Settings(seção)` |
| Toast | `bloody.base.toast(texto)`, ou `.Toast { text, tone, undo: .Some((rótulo, asks)) }` |
| Copiar texto ou imagem, abrir link, escolher arquivo | `.Copy`, `.CopyPicture(arquivo)`, `.Link` (só http, https, mailto, tel), `.PickFiles { from, tag, .. }` com volta em `heard(.Files)` |
| Teclado em um campo | `.Focus(tag)`, com o `tag` de `kit.Field` ou `kit.tag`. Funciona também em modal |
| Compositor | `.Write { place, show }`, `.Draft { .. }` |

Um pedido que falta é uma linha em `Ask` e uma em `State.run`. O `match` obriga a tratar.

## Menu
O estado guarda `menu: kit.Menu<Act>`. Abrir: `s.menu.show(rect, itens)`, com o `rect` de `kit.icon_button_at` ou de `kit.pointer(evento)` no clique direito. Pintar em `layer`: `kit.menu(mut v, c.t, s.menu) { m => .Menu(m) }`. Em `on`: `if s.menu.on(x) is .Some(act)`. Teclado, submenu e posição já vêm prontos.

## Modal
Em `layer`: `kit.modal(mut v, t, chave, kit.Dialog { title, close }, .Shut) { mut v => .. }` e `kit.actions` para os botões. Esc e clique fora mandam a mensagem de fechar; o foco volta para onde estava.

## Textos
Sem arquivo de textos. O par fica ao lado do uso: `c.l.t("Archive", "Arquivar")`; plural `c.l.n(n, "reply", "replies", "resposta", "respostas")`. Datas em `c.now`: `at`, `day`, `short`, `relative`, `when`, `shared`. Nunca escreva texto de tela fora disso.

## Decisões por conta
Pergunte `st.caps(conta)` e `st.chat_actions(slot)`, nunca a rede. A rede só escolhe forma do portrait, selo e estilo.

## Blocos de mensagem
`app/content/blocks.blood` tem duas tabelas, `measure` e `draw`, com um braço por tipo de `model.Block`. Um renderer é um arquivo da pasta com o par `x_measure` e `x_draw`. `text.blood` é o exemplo; o que falta usa `plain.blood`.
- `measure` devolve `Extent { w, h, end }`. `end` é onde termina a última linha de texto, para o balão pôr a hora ao lado; `.None` põe a hora embaixo.
- `Env` diz a mensagem, a conta, a largura máxima, a cor do fundo e se o estilo é de linhas. O mesmo renderer serve balão e linha.
- Clique: `Msg` de `blocks.blood` (`Link`, `Person`, `Chat`, `Look`, `Do`, `Get`). Estado do bloco (aberto, tocando) fica em `content.State`, por mensagem.
- **O que muda o desenho e não está no store entra em `content.rev(s, slot)`.** Sem isso a linha fica com o desenho antigo.

## Conversa
`app/chat`: `rows.blood` escolhe `bubble` ou `flat` por `caps.layout` e desenha dia, "Novas", aviso e reações. `chat.blood` cuida da lista: `turn` (outro lugar), `follow` (depois de cada mudança do store), `tend` (depois de cada quadro: pede histórico, marca lida), `seek` (vai até uma mensagem). Clique direito chega em `Msg.Menu(slot, onde)`; o menu vai em `chat.layer`.

O mesmo módulo desenha a thread e pode desenhar uma prévia: `bloody.chat.State.new(.Palette)`.

## Fotos
Por caminho. `c.pics.get(caminho, w, h)` devolve a imagem se está pronta, e `kit.wish(mut v, caminho, w, h)` no mesmo nó pede que seja decodificada. Portrait já faz os dois. Use `bloody.base.picture(st, conta, pic)` para o caminho: ele leva a versão da foto. Arquivo que ainda não baixou: `kit.wish_remote(mut v, conta.n, endereço)`.

## Emoji
Um só lugar: `app/base/emoji.blood`. `smile(...)` acha o texto ou a figura (emoji do workspace, apelido, figura do Slack), `Smile.span` entra numa linha de `pkg/rich`, `Smile.mark` pede a figura e `emoji(...)` desenha sozinho.

## Cantos
Número solto depois de `radius:` é erro. Caixas usam `t.rad(n)`; chips, reações, dias e botões redondos de ícone usam `t.pill(altura)`: os dois ficam retos quando o Hyprland usa cantos retos. Sempre redondos: portraits, selos, presença, chaves, trilhos, balão e campo do WhatsApp (`kit.BUBBLE`).

## Conta e janela
`bloody.base.label(st, conta)` é o nome curto da conta. `c.shown` é falso com a janela escondida: nada anima nem lê mensagens. `bloody.chat.find_here` abre a busca na conversa do jeito de cada rede.

## Foco e avisos
O nó focado pelo teclado ganha sozinho o anel de 2 px em `caret_ink` (herdado, acento por padrão). Uma área que só ouve entrada, sem cor de hover, não ganha anel. O aviso (`Ask.Toast`) toma o lugar da busca na barra do topo; sem botão, some quando a página muda.

## Linhas com memória
`v.col_rev` e `v.row_rev` guardam o desenho enquanto `rev` não muda. Comece de `c.rev()` e misture o resto com `bloody.base.mix`. **Dentro de `v.scope` nada é guardado**: em lista longa, chame `col_rev` na view de fora com um `wrap` e use `v.scope` só dentro da linha, como em `chat.draw`. Dentro da linha, a roda do mouse precisa ser repassada (`touch` em `rows.blood`).

## Rodar
- `--demo`: adapters reais com serviços falsos (`helpers/demo`), sem tocar em conta, config ou cache.
- `--demo --fake`: contas inventadas em `app/net/fake.blood`, sem processo. Ctrl+J traz uma mensagem. `--many` põe 10.000 mensagens em "histórico".
- `--demo --first-run`: sem contas salvas. `--demo --wa="--install-fail download"`: argumentos para as contas falsas de WhatsApp.
- `--demo --keep`: guarda configurações e memória (última conversa, lugar, rascunhos) na pasta do demo, para testar o reinício.
- `--script ARQ`: sem janela, com cliques e PNG. `--lang=en`, `--colors=original`, `--size=1280x800`, `--thin`, `--reduced`, `--stats` (tempo de cada volta; `start` é a primeira, antes da janela).
- `BLOODY_OPEN=1`: abre a janela junto com o app, mesmo com as opções de abrir escondido.
- `--update=ready|running|restart|manual` com `--demo`: mostra os avisos de versão nova.
- `BLOODY_DEMO_DIR`: outra pasta para o demo, para rodar dois ao mesmo tempo. O nome da pasta precisa ser `bloody-chat-demo`.
