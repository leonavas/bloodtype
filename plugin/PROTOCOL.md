# Bar protocol, version 1

The widget and the command line talk to the app through a Unix socket. JSON lines in UTF-8, one object per line, no answer ids.

- Socket: `$XDG_RUNTIME_DIR/bloody-chat/app.sock` (demo mode: `bloody-chat-demo`). The folder is 0700, and the app refuses another user.
- `app.open` beside it exists while the app runs. The widget looks at it before it connects.
- `BLOODY_SOCKET` gives the widget another socket, for tests.

## Limits

| What | Limit | Past it |
|---|---|---|
| Clients | 8 | the new one is closed |
| Line to the app | 16 KiB | the client is closed |
| Lines waiting for a slow client | 1 MiB | the client is closed |
| JSON depth | 8 | `error` |
| Link | 4096 bytes | `error` |
| Rows, messages of a card | 20, 5 | cut to the limit |
| Text of a message in the card | 240 bytes | cut |
| Line to the widget | 256 KiB | the widget drops it |

A line that the app does not understand gets `error`, and the client stays. New fields can come in version 1: ignore the ones you do not know.

## To the app

Each request has `op`. The answer is `ok` or `error`, except where noted.

| `op` | Fields | Does |
|---|---|---|
| `hello` | `v`: 1, `options` | Subscribes: `hello`, then `state` and its changes. Another version gets `error` and is closed |
| `options` | `options` | New settings of the widget |
| `card` | `open`, `rows`, `messages`, `quiet`, `mentionsOnly`, `threads`, `reactions` | While open, sends `card` and its changes. No answer |
| `toggle` `show` `hide` `quit` | | The window. `hide` keeps the app running |
| `open` | `link` | Opens a chat, a message or a thread. Also Slack and WhatsApp links |
| `read` | `link` | Marks the chat or thread as read |
| `readAll` | `account` | Marks all as read; without `account`, in all of them |
| `away` | `on` | Presence, in the accounts that have it |
| `pause` | `minutes` (1 to 525600), `account` | Pauses notifications |
| `resume` | `account` | Ends the pause |
| `dialog` | `name`: `status`, `preferences`, `accounts` | Shows the window with that dialog |
| `checkUpdate` `update` | | The updater |
| `status` | | Answers `status`. Needs no `hello` |
| `demo` | `what`: `message`, `reaction` | Demo mode only |

`options` has only the keys that the user set in the widget; for the others the app's own value counts: `specialWorkspace` (letters, digits, `-`, `_`; up to 32), `openInSpecial`, `hides`, `launchForeground`, `autoStart`, `notifications`, `notificationText`.

A link of the app is `bloody:ACCOUNT/CHAT[/MESSAGE[/THREAD]]`, each part percent-encoded. The widget does not build links: it sends back the ones that it got.

## To the widget

Each event has `e`.

- `hello`: `v`, `version`, `demo`.
- `state`: `signedIn`, `connecting`, `paused` (all accounts, by you), `window` (`closed`, `parked`, `open`, `focused`), `lang`, `clock24`; the numbers `direct`, `mentions`, `channels`, `silentChannels`, `mutedChats`, `waiting`, `replies`, `named` (mentions in threads, also in `direct`); `update` (`checking`, `available`, `updating`, `restart`, `manual`) and `newVersion`; `updates` (there is an address for them); `options` (the values in use); `accounts`: `key`, `name`, `net` (`whatsapp`, `slack`), `live`, `needsYou`, `pausedUntil` (seconds, -1 without end), `byYou`, `away`.
- `card`: `rows`, `threads`, `reactions`, and `hidden`, `hiddenThreads`, `hiddenReactions`.
  - Row: `net`, `kind` (`direct`, `group`, `channel`, `private`), `name`, `pic` (a file on this disk), `initials`, `plate`, `ink`, `account`, `mentions`, `count`, `at` (seconds), `chat` (link for `read`), `link` (link for `open`), `messages`.
  - Message: `by` (only where the author changes) and `runs`: `t` text, `m` bits (1 bold, 2 italic, 4 strike), `p` picture file, `moves`.
  - Thread: a row with `root`, the first message. Reaction: `who`, `emoji` (`t`, `p`, `moves`), `text`, `at`, `link`.
- `reaction`: a new reaction to a message of yours: `t`, `p`, `moves`. Not sent for a paused account.
- `setting`: `key`, `value`. The app changed a shared setting; the first widget writes it in `shell.json`.
- `ok`; `error` with `text`; `status`.

Texts come from other people. The widget draws them as plain text, or escapes them before it adds its own marks, and opens only pictures with an absolute path.
