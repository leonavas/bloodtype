# WhatsApp bridge contract

Bloodtype runs [rustzap](https://github.com/leonavas/rustzap) 0.2.0 with the `omawhats` profile, which keeps this contract. The contract was read from the Go bridge of omawhats: the sources and line numbers below are of that bridge, and so are the details of its insides. Section 2, `install`, `refused` and the import errors are of Bloodtype and rustzap.

Source read: `/home/leonavas/projects/personal/omawhats` at `236c981` (0.3.9). Paths below are relative to that repo.
The bridge was not started and no user data was read: everything here comes from the source.

## 1. Verdict on N accounts

**One process per account. The Go code can be reused unmodified.** Each account needs its own `<data dir>` and its own `<cache dir>`; both are plain argv.

| Point | Finding | Source | What to do |
|---|---|---|---|
| Account per process | `container.GetFirstDevice` + one `whatsmeow.Client`. One `session.db` = one account. No account argument, no way to add a second one | `bridge/main.go:278`, `:291` | One process per account |
| Hardcoded paths | None for data or cache: `os.Args[1]`, `os.Args[2]` | `bridge/main.go:260-266` | Give `accounts/<uuid>` dirs. Do not use the JID as the name: it does not exist before pairing |
| Hardcoded sibling path | `migrate` rewrites stored paths from `<parent of cache dir>/whatsapp-claude/media`, once per DB | `bridge/store.go:157-165` | No effect on new accounts |
| Ports | None. No TCP or UDP listener | whole `bridge/` | Nothing |
| Sockets | One mpv IPC socket per process in a random `omawhats-mpv-*` temp dir | `bridge/player.go:75-83` | Nothing |
| Locks | **None.** Nothing stops two processes on the same data dir. SQLite is WAL with `busy_timeout(5000)`, so the second one opens it too, then WhatsApp replaces the stream of the first (`replaced`) | `bridge/main.go:274`, `:282`, `:485` | The host must take its own lock (for example `flock` on `<data>/lock`) |
| Process globals | `cacheRoot`, `player`, `calls`, `fileQ`, `inFlight`, `reuploads`, `askedVerified`, `enc` are package globals | `main.go:175,253`, `player.go:32`, `calls.go:51`, `media.go:56`, `download.go:526`, `biz.go:229` | They forbid N accounts **inside one process** without a refactor. They are harmless with N processes |
| Event origin | No event carries an account id | `bridge/main.go:180` | Tag each line by the process it came from |
| ID collisions | The same person has the same JID in two accounts, and a message id can be in both (you in both sides of a chat) | - | Key everything by `(account, jid)` and `(account, jid, msgId)` |
| Audio | One mpv **per process**: two accounts can play at the same time | `bridge/player.go` | On `play`, send `stop` to the other processes |
| Build | `run.sh` builds into `<data>/bin` and keeps Go's caches in `<cache>/go`. With one data dir per account, **each account repeats the download (about 700 MB) and the build** | `bridge/run.sh:16`, `:25`, `:41` | Do not use `run.sh` per account. Build once into a shared folder, then exec `omawhats-bridge <data> <cache>` directly. This is the only real change, and it is outside the Go code |
| Cache budget | 900 MB per process, over the whole `<cache>` | `bridge/download.go:369-396` | Total is N x 900 MB. Editing the constant is the only way to change it |
| Presence | Each account has its own online flag | `bridge/send.go:210` | Send `presence` to each process. In a unified inbox, decide if focus makes all accounts online or only the one of the open chat |
| Device name | "Omarchy", desktop icon, for every account | `bridge/main.go:272` | Cosmetic. Changing it needs a Go edit |
| Existing session | The plugin uses `~/.local/share/omawhats`. The same linked device cannot be used by the plugin and by the new app at the same time | `Service.qml:26-28` | Pair again (safe, uses one more of the linked-device slots), or move the folder with the plugin off. Never copy it and run both |

Useful edits, none mandatory: a configurable device name; `InitialAutoReconnect` (see 8); a retry after a failed first `Connect`; a flag for the cache budget.

**Demo or fake mode: none exists.** No env var, no flag, no fixture, no `_test.go` in the repo. The screenshots in the README are said to use made-up people, but the code that made them is not in the repo. To develop without WhatsApp, write a fake process that speaks section 3 on stdin/stdout. `OMAWHATS_OPEN=1` (`Service.qml:158`, `:168`) and `OMAWHATS_UPDATE_DEV=1` (`core/Updater.qml:26`) are app-side switches, not a demo mode.

## 2. Build and start

`pkg/wa/hub.blood` does it, with two shell scripts.

1. `FETCH`, one time for all the accounts: downloads `rustzap-<arch>` of the fixed version to `<app data>/bin/rustzap-<version>` and checks the SHA-256 kept in the source. It emits `{"t":"install","state":"start"}`, then `done`, or `failed` with `error` `arch`, `download` or `checksum`, and `exit 3`. At the end, `{"t":"bin","path":...}`. Its log is `<app data>/bin/install.log`.
2. `START`, for each account: `umask 077`, both folders with 0700, `<data>/bridge.log` rotated over 5,000,000 bytes, stderr sent to it, `flock` on `<data>/lock` (`{"t":"locked"}` and `exit 4` when taken), then `exec rustzap --mode=omawhats --live <data> <cache>`.

`--live` is required: without it the program exits 2. rustzap also locks `<data>/bridge.lock`.

### Environment read by the binary

| Variable | Use | Source |
|---|---|---|
| `XDG_RUNTIME_DIR` | Base of the mpv socket dir; else the system temp dir | `player.go:75-79` |
| `DBUS_SESSION_BUS_ADDRESS` | Used by godbus for `notify` | `notify.go:26` |
| `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY` | Through Go's default transport for normal media. The official static media client and the link preview client use no proxy | `security.go:44-46`, `linkpreview.go:187` |
| `PATH` | Finds the external tools | - |

No variable is specific to the bridge.

### External programs

| Program | Used for | If missing |
|---|---|---|
| `mpv` | Voice notes and audio (`player.go:85`) | `player` event with `error` |
| `ffmpeg` | Validate each received video, poster frame, thumbnail of sent video, waveform, WebP/AVIF link pictures (`download.go:753`, `:209`, `media.go:341`, `:372`, `linkpreview.go:381`) | **Received videos are refused** (`errRefused`, not retried until restart). The rest degrades |
| `ffprobe` | Length of sent audio and video (`media.go:330`) | Length 0 |
| `magick` | Crop the profile photo to 640x640 JPEG q90 (`me.go:103`) | `error` `set_photo` |

## 3. Transport and framing

- JSON Lines, UTF-8, one object per line, `\n`. Commands on **stdin**, events on **stdout**. Logs on **stderr** only.
- Command key: `c`. Event key: `t`.
- One stdin line can be up to 16 MiB (`main.go:350`). A longer line ends the read loop, and the process exits.
- A line that is not valid JSON, or an unknown `c`, is ignored with no answer (`main.go:353`).
- Go's encoder escapes `<`, `>` and `&` as `\u003c` and so on. Parse with a real JSON parser.
- **No request ids and no acknowledgement.** Match an answer by its content (`chat`, `id`, `query`, `url`).
- Most commands run in their own goroutine, so answers can come in any order. **Two fast `send` commands can leave out of order.** Exceptions: `chat_action` and `sticker_fav` share one ordered queue (`chats.go:348`); `send_file` keeps its order (`media.go:63-126`); avatars use 3 workers (`main.go:315`).
- Queue limits: avatars 4096 (extra requests are dropped silently, `main.go:412`), chat actions 64 (then stdin blocks), files 256 (then stdin blocks).
- End of stdin: the bridge stops mpv, disconnects and exits 0 (`main.go:458-461`). SIGTERM ends it at once.
- The QML client queues up to 500 commands while the process is down and flushes them at start (`core/Bridge.qml:28-32`, `:69-74`).

## 4. Files

`<data>` is `$XDG_DATA_HOME/omawhats`, `<cache>` is `$XDG_CACHE_HOME/omawhats` in the plugin.
`<chat_id>` below is `chat + "_" + id` with `@ . : /` replaced by `_`.

| Path | Content | Life |
|---|---|---|
| `<data>/session.db` | whatsmeow session, contacts, keys (WAL) | Device row deleted on logout |
| `<data>/app.db` | `chats`, `messages`, `media`, `reactions`, `votes`, `receipts`, `fav_stickers`, `meta` (`store.go:19-132`) | Emptied and vacuumed on logout |
| `<data>/avatars/<jid>.jpg` | Small avatar, preview size (`@ . :` to `_`) | Fetched again after 24 h; removed after 7 days not asked |
| `<data>/avatars/<jid>.none` | "Has no picture" marker | 24 h |
| `<data>/pictures-checked-v3` | Marker of the one-time cache check | Permanent |
| `<app data>/bin/rustzap-<version>` | Binary, one for all accounts (`FETCH`) | Old ones deleted on install |
| `<data>/before-rustzap/` | Copy of the databases of a Go bridge, made by rustzap before the import | Stays, also after a logout |
| `<data>/bridge.log`, `.log.1` | Log (`START`) | Rotated at 5 MB |
| `<cache>/media/<chat_id>.<ext>` | Media file; `ext` from the MIME type, else `bin` (`download.go:349`, `:309`) | 7 days not seen |
| `<cache>/media/<chat_id>.thumb.jpg` | Thumbnail inside the message | same |
| `<cache>/media/<chat_id>.frame.jpg` | Video poster, up to 720 px wide | same |
| `<cache>/media/<chat_id>.x.jpg` | Small picture of a link, place or invite (`x.thumb`) | same |
| `<cache>/media/<chat_id>.link.jpg` | Large link picture (`x.link.image`) | same |
| `<cache>/media/photo_<jid>_<picture id>.jpg` | Full profile picture | same; older ones of that person are removed |
| `<cache>/media/preview_<24 hex>.jpg` | Picture of a typed link | same |
| `<cache>/stickers/<sha256 b64 with / to _, + to ->.webp` | Sticker panel files | 7 days not seen |

Dirs are 0700, files 0600. "Seen" means the mtime, set each time a message with that media is read (`download.go:360`).
The sweep runs at start and each hour: over 900 MB it removes the oldest media, but nothing seen in the last hour (`download.go:377-431`).

App-side files, not the bridge's: `<config>/settings.json`, `<cache>/paste/*`, `<cache>/voice/*` (`Service.qml:82`, `:659`, `:706`).

### Limits

| Kind | Bytes | Pixels | Format |
|---|---|---|---|
| Thumbnail | 2 MB | 1600x1600 | JPEG |
| Photo | 32 MB | 4096x4096 | JPEG, PNG, GIF, WebP |
| Sticker | 4 MB | 1024x1024, 500 frames max, 20 ms min per frame | WebP |
| Avatar, profile photo | 16 MB | 4096x4096 | JPEG |
| Voice note / audio | 64 MB / 256 MB | - | - |
| Video, document | Declared size + 64 KiB, else 2 GB | 4096x4096 (video) | MP4/QuickTime or Matroska/WebM (video) |

Source: `picture.go:36-47`, `download.go:721-740`, `:770-784`. Three downloads at a time, 2 min each (`download.go:713`, `:638`). Media refused once is not fetched again until the process restarts.

## 5. Objects

### `Msg` (`main.go:34-69`)

| Field | Type | Notes |
|---|---|---|
| `chat`, `id` | string | Key of the message |
| `sender` | string | JID |
| `name` | string | `""` for you; saved name; business name; `~push name`; or `+number` |
| `from_me` | bool | |
| `ts` | int | Unix seconds |
| `expires_at` | int? | Disappearing message deadline |
| `kind` | string | `text image video gif ptv audio ptt document sticker location live_location contact poll event invite call card system revoked view_once placeholder unsupported` |
| `text` | string? | Body or caption, raw WhatsApp markup; mentions as `@digits` or `@all` |
| `edited`, `star` | bool? | |
| `status` | int | -1 failed, 0 pending, 1 sent, 2 delivered, 3 read, 4 played |
| `fwd` | int? | Forwarding score, at least 1 |
| `quote` | Quote? | `{id, from, name, kind, text?, thumb?}` |
| `mentions` | list? | `{user, jid, name, me?, all?}`; `user` is the digits in the text, or `all` |
| `reactions` | list? | `{emoji, count, mine?, by:[{jid, name}]}`, most used first |
| `votes` | list? | One per option, in order: `{count, mine?, by:[{jid, name}]}`. Absent until someone votes |
| `media` | Media? | See below |
| `x` | object? | See below |
| `card` | object? | `{title?, footer?, buttons?:[{text, url?, kind: url\|reply\|call\|copy\|list}]}`; 10 buttons max |

### `Media` (`download.go:32-58`)

`{kind: audio|image|video|ptv|document|sticker, mime?, secs?, ptt?, w?, h?, thumb?, gif?, file?, size?, name?, pages?, wave?:[64 ints 0-100], animated?}`.
`thumb` and `file` are absolute paths. `file` is present only when the file is in the cache.

### `x` by kind (`content.go`, `chats`, `calls.go:25-34`)

| Kind | `x` |
|---|---|
| `text` with a preview | `{link:{url, title, desc, image?, w?, h?}, thumb?}` |
| `location` | `{loc:{lat\|null, lon\|null, name, addr, url}, thumb?}` |
| `live_location` | `{loc:{lat\|null, lon\|null, ...}, thumb?}` |
| `contact` | `{contacts:[{name, phones:[{number, wa?}]}]}` |
| `poll` | `{poll:{options:[string], multi}}`; 12 options max |
| `event` | `{event:{name, desc, start, end, canceled, place?}}` |
| `invite` | `{invite:{group, jid, code}, thumb?}` |
| `call` | `{call:{video, group?, outcome: answered\|elsewhere\|missed\|rejected\|unanswered\|ongoing, secs?, id?, phone?}}` |
| `view_once` | `{of: <original kind>}` |
| `system` | `{sys:{type, value?, people?:[{jid, name}]}}` |

`sys.type`: `group_create group_subject group_icon group_description group_restrict group_announce group_add group_remove group_leave group_join group_promote group_demote change_number ephemeral security_code pin unpin` (`content.go:278-343`, `:131`, `message.go:395-430`).
`value`: string (create, subject, description), bool (restrict, announce), seconds as number or string (ephemeral).

### `Chat` (`main.go:82-118`)

`{jid, name, kind: user|group|self|official, phone?, ts, unread, marked?, pin?, archived?, mute?, fav?, ro?: official|admins|left|cant, verified?, last?}`.
`pin` is the pin time (newest on top); `mute` is Unix seconds or -1 for always; `fav` is its place from 1. `name` can be empty: the app writes the number.
`last`: `{id, expires_at?, from_me, status, kind, text? (300 bytes max, mentions already by name), who? (groups, not yours), secs?, file?, x?}`. `last.x` comes only for `system call poll view_once contact event`.

### `me` (`main.go:338-346`)

`{jid, phone, name, lid, business: bool, businessName}`.

## 6. Commands (app to bridge)

Every field is optional in the JSON decoder; the ones listed are the ones the command reads. "Answer" is what comes on success.

| `c` | Fields | Effect and limits | Answer | Errors (`error.code`) | Source |
|---|---|---|---|---|---|
| `chats` | - | Send the whole list again. **The QML app never sends it** | `chats` with `full:true` | - | `main.go:357` |
| `history` | `chat`, `limit` (60), `before`, `before_id` | Page of messages, oldest first. Also checks once if a business is verified | `history` | - | `store.go:538` |
| `older` | `chat` | Asks the phone for 50 messages before the oldest one here | `older`, later `refresh` with `older:true` | - (`asked:false`) | `store.go:584` |
| `unread` | `chat`, `limit` | Newest messages of others, at most the unread count. Only missed calls count. `limit` 0 gives an empty list | `unread` | - | `store.go:566` |
| `send` | `chat`, `text`, `reply?`, `preview?` | Text is trimmed; empty is ignored. Mentions `@digits` (5 or more) and `@all` in groups. Uses the preview only if its URL is still in the text. Unarchives the chat | `message` (status 0), then `status` 1 | `read_only_<ro>`, `send` (and `status` -1) | `send.go:66` |
| `link_preview` | `text` = URL | GET of the page (1 MB, 10 s), public addresses only; picture 8 MB, 20 s. Kept in memory per URL | `link_preview` | - (no `preview`) | `linkpreview.go:161` |
| `react` | `chat`, `id`, `text` = emoji | `""` removes yours. Shown at once, undone on failure | `message` | `react` | `react.go:113` |
| `vote` | `chat`, `id`, `options` | Option names; `[]` takes the vote back. Undone on failure | `message` | `vote` | `poll.go:132` |
| `edit` | `chat`, `id`, `text` | Only yours: text, or a caption of image, video, document. Undone on failure | `message` | `edit` | `msgs.go:111` |
| `delete_msgs` | `chat`, `ids`, `everyone` | For everyone: only yours, one by one. For me: local, then app state | `message` with `revoked`, or `removed` | `revoke`, `delete_for_me` | `msgs.go:150` |
| `star` | `chat`, `ids`, `action` = `unstar` or other | Local, then app state. **Not undone** on failure | `message` each | `star` | `send.go:237` |
| `send_file` | `chat`, `path`, `kind`, `name?`, `caption?`, `reply?`, `temp?` | `kind`: image, video, audio, ptt, document, sticker. A MIME type that does not fit the kind makes it a document. Audio, voice and sticker captions follow as a text. `temp` deletes the file after | `message` (0), `message` again after upload, `status` 1 | `read_only_<ro>`, `send_file` (and `status` -1) | `media.go:63` |
| `read` | `chat`, `quiet` | Zeroes unread, sends receipts for up to 50 messages. `quiet` tells only your devices | `chats` | - (log only) | `send.go:137` |
| `chat_action` | `chat`, `action`, `secs?`, `quiet?` | See the list below. Local first, undone on failure except `clear` and `delete` | `chats`; also `cleared` | see below | `chats.go:362` |
| `search` | `text`, `chat?` | No chat: contacts without a chat (30), messages (60), number check. With chat: 200 messages. `LIKE`, so accents matter in message text | `search` | - | `groups.go:338` |
| `media_list` | `chat`, `kind` | `media` (400: image, video, gif), `docs` (300), `links` (300, text only) | `media_list` | - | `groups.go:418` |
| `msg_info` | `chat`, `id` | Who got, read, played | `msg_info` | - | `msgs.go:161` |
| `contacts` | - | Saved contacts and businesses, by name | `contacts` | - | `groups.go:308` |
| `starred` | - | 300 newest of all chats | `starred` | - | `main.go:395` |
| `profile` | `chat` | Person, business or group data, then the big photo | `profile`, then `photo` | - (`error` inside) | `groups.go:147` |
| `set_name` | `text` | 1 to 25 characters | `me` | `set_name` | `me.go:29` |
| `set_about` | `text` | 1 to 139 characters | `about` | `set_about` | `me.go:58` |
| `set_photo` | `text` = path, `""` removes | Center crop 640x640 | `photo`, `photo_set`, `avatar` | `set_photo` | `me.go:96` |
| `avatar` | `chat` | Small picture; waits for the connection | `avatar`, or **nothing** on a network error | - | `groups.go:67` |
| `subscribe` | `chat` | Presence of a person. Ignored for groups and offline | later `presence` | - | `send.go:226` |
| `typing` | `chat`, `state` = composing, recording, paused | Ignored offline | - | - | `send.go:190` |
| `presence` | `state` = available or other | Online or not. Kept and sent again on reconnect | - | - | `send.go:210` |
| `sticker_fav` | `chat`, `id`, `action?` = favorite, unfavorite | No action only asks | `sticker_fav`, or nothing if the keys are missing | `sticker_fav` | `stickers.go:102` |
| `stickers` | - | All favorites, then up to 40 recent. Downloads each first, so it can be slow | `stickers` | - | `stickers.go:196` |
| `send_sticker` | `chat`, `reply?`, and `from`+`id` (recent) or `name` = hash (favorite) | No upload | `message` (0), `status` 1 | `sticker`, `send`, `read_only_<ro>` | `stickers.go:274` |
| `forward` | `chat`, `ids`, `to` | Text and media with keys. Not cards, polls, places, contacts | `message` per target, `status` | `forward_some`, `forward`, `read_only_<ro>` | `forward.go:89` |
| `chat_subs` | - | Line under each chat in the forward dialog. The last name can be the literal `\u0000you` | `chat_subs` | - | `forward.go:157` |
| `download` | `chat`, `id`, `auto` | `auto` never asks the phone. A click can: 30 s for a new upload, 20 s for lost keys | `media` | - (`error` or `skipped` inside) | `download.go:552` |
| `play` | `chat`, `id`, `path`, `pos`, `speed` | Also sends the "played" receipt of a received voice note | `player` | `player.error` | `player.go:38`, `:202` |
| `pause`, `resume`, `stop` | - | | `player` | - | `player.go:52-63` |
| `seek` | `pos` (seconds) | | `player` | - | `player.go:56` |
| `speed` | `speed` | | - | - | `player.go:60` |
| `pair_phone` | `phone` | Digits only are kept, 8 minimum. Only while pairing | `pair_code` | `pair_phone_number`, `pair_phone` | `pair.go:81` |
| `notify` | `app`, `title`, `text` (markup), `icon`, `exec` (JSON argv as a string) | D-Bus `Notify`. `exec` goes in the hint `omarchy-exec-argv`. No id and no click event come back | - | - (log only) | `notify.go:22` |
| `logout` | - | Unlinks on the phone too, wipes, exits 0. Offline: nothing changes | `state` `logged_out` | `logout` | `main.go:446` |

`chat_action.action` (`chats.go:384-463`):

| Action | Notes | Error |
|---|---|---|
| `archive`, `unarchive` | Archive also unpins | `archive` |
| `pin`, `unpin` | 3 pins max | `pin_limit`, `pin` |
| `read` | Same as `read`, plus app state; `quiet` applies | - |
| `unread` | Mark by hand | `unread` |
| `mute`, `unmute` | `secs`; 0 is always | `mute` |
| `favorite`, `unfavorite` | Local only until a favorites list came from the phone (the version is unknown before) | `favorite` |
| `clear` | Drops messages, keeps the row | `clear` (not undone) |
| `delete` | Drops messages and the row | `delete_chat` (not undone) |

## 7. Events (bridge to app)

| `t` | Fields | When | QML app uses it | Source |
|---|---|---|---|---|
| `install` | `state`: start, done, failed; `error`: arch, download, checksum | From `FETCH`, not from the binary | - | `pkg/wa/hub.blood` |
| `state` | `state`, `me?`; with `refused`: `why`, `until` | See section 8 | Yes | `main.go`, `pair.go` |
| `qr` | `code`, `rows` (strings of 0 and 1, no border), `timeout` (s) | New QR while pairing | `rows`, `code` | `pair.go:61` |
| `pair_code` | `code`, `phone` | After `pair_phone` | `code` | `pair.go:92` |
| `sync` | `progress` (0-100), `type` | Each history sync block | `progress` | `message.go:498` |
| `offline_sync` | `total`, `done` | Messages missed while offline | **Ignored** | `main.go:494` |
| `me` | `me`, `name` | Name changed here or on the phone | Yes | `main.go:554`, `me.go:50` |
| `about` | `about` | After `set_about` | Yes | `me.go:90` |
| `photo_set` | `removed` | After `set_photo` | Yes | `me.go:127` |
| `chats` | `full`, `chats`, `gone` | Changed rows only, at most each 300 ms; at once after an action | Yes | `store.go:330` |
| `message` | `msg`, `new?` | New, changed, reacted, voted, uploaded... `new:true` only for news (others' messages, timed-out missed calls) | Yes | `main.go:513`, `react.go:150`, `calls.go:180` |
| `history` | `chat`, `msgs`, `more`, `page` | Answer | Yes | `store.go:560` |
| `older` | `chat`, `asked` | Answer | Yes | `store.go:601` |
| `refresh` | `chat`, `older?` | On-demand history arrived, or a group notice | Yes | `message.go:490`, `:433` |
| `removed` | `chat`, `ids`, `expired?` | Deleted for me, or expired | Yes | `msgs.go:34`, `expiry.go:281` |
| `cleared` | `chat`, `deleted` | Chat cleared or deleted, here or elsewhere | `chat` | `chats.go:202` |
| `status` | `chat`, `ids`, `status` | Ticks. In a group, read only when all have read | Yes | `message.go:707` |
| `read` | `chat` | Read on another device | **Ignored** (`chats` has it) | `message.go:648`, `chats.go:269` |
| `reaction` | `chat`, `id`, `emoji`, `who`, `ts` | Someone reacted to yours. The changed `message` also comes | Notification | `message.go:129` |
| `typing` | `chat`, `jid`, `who`, `state`: composing, recording, paused | | Yes | `main.go:534` |
| `presence` | `jid`, `online`, `last_seen?` | After `subscribe` | Yes | `main.go:537` |
| `avatar` | `jid`, `path` (`""` is none), `changed?` | Same path is reused: `changed` means reload it | Yes | `groups.go:115` |
| `photo` | `chat`, `path`, `error?` | Big picture | `path` | `photo.go:22` |
| `profile` | See below | Answer | Yes | `groups.go:147` |
| `media` | `chat`, `id`, and one of `path`, `error` (`unavailable`), `skipped` | End of a download | Yes | `download.go:534-546` |
| `thumb` | `chat`, `id`, `path` | Poster frame ready | Yes | `download.go:221` |
| `player` | `chat`, `id`, `pos`, `dur`, `playing`, `ended?`, `error?` | On change, and 4 times a second | Yes | `player.go:184`, `:172` |
| `search` | `query`, `chat`, `contacts` `[{jid,name,phone}]`, `messages`, `number?` `{jid,phone,exists}` | Answer | Yes | `groups.go:340` |
| `media_list` | `chat`, `kind`, `msgs` | Answer | Yes | `groups.go:431` |
| `msg_info` | `chat`, `id`, `receipts` `[{jid,name,delivered,read,played}]`, `others?` (groups) | Answer | Yes | `msgs.go:169` |
| `contacts` | `contacts` `[{jid,name,phone,push}]` | Answer | Yes | `groups.go:327` |
| `starred` | `msgs` | Answer | Yes | `main.go:401` |
| `stickers` | `stickers` `[{hash?,chat?,id?,path,fav?}]` | Answer | Yes | `stickers.go:269` |
| `sticker_fav` | `chat`, `id`, `fav` | Answer, or undone | Yes | `stickers.go:116` |
| `chat_subs` | `subs` `{jid: text}` | Answer | Yes | `forward.go:210` |
| `link_preview` | `url`, `preview?` `{url,title,desc,image?,w?,h?}` | Answer | Yes | `linkpreview.go:164` |
| `unread` | `chat`, `msgs` | Answer | Bar card | `store.go:578` |
| `error` | `code`, `text`, `fatal?` | See section 9 | Toast | `main.go:187`, `:332` |

`profile` fields (`groups.go:152-304`, `biz.go:83-111`):

- All: `chat`, `counts {media, docs, links}`, `starred`, `name?`.
- Official account: `official:true`.
- Group: `group:true`, `about`, `created`, `announce`, `locked`, `owner?`, `members [{jid,name,phone,admin,me,push?}]` (you, admins, named, rest), `admin` (you are one). On failure only `error`.
- Person: `push`, `saved`, `about?`, `phone?`, `self`, `business`, `biz`, `common [{jid,name}]|null`.
- Business: `description`, `website [..]|null`, `address`, `email`, `category`, `hours [{day 0=Monday, mode: specific_hours|open_24h|appointment_only, open, close}]` (minutes), `tz?` (UTC offset, s), `maps?`.
- `common` is only the groups where that person wrote a message stored here, not the full list (`groups.go:293-301`).

## 8. Lifecycle

```
install:start -> install:done        (FETCH, only when the binary is missing)
state:starting
  no session:  state:pairing -> qr (repeats) -> state:qr_timeout -> state:pairing -> ...
               state:paired (me) -> state:ready -> sync 0..100
  session:     state:connecting (me) -> state:ready (me)
running:       state:offline <-> state:ready
               state:replaced        (another client took this device; no automatic return)
               state:refused         (why: clock | outdated | banned; until: Unix seconds, 0 when unknown)
               state:logged_out      (then the process exits 0)
```

- **Start without a session** wipes `app.db`, avatars and media first (`main.go:304-306`).
- **QR**: a round has several codes. After the last one, `qr_timeout`, disconnect, new round, for ever (`pair.go:44-78`).
- **Pairing by number**: possible only while the QR round is connected. Returns an 8-character code. The phone sees "Chrome (Linux)" for this method (`pair.go:87`).
- **After pairing**: whatsmeow reconnects by itself; the first history sync brings chats and messages with `sync` progress.
- **On ready**: presence, group list, one-time app state reads (`resynced`, `calls`, `stickers` in `meta`), business names, own avatar (`main.go:465-478`).
- **Reconnect**: whatsmeow does it. `Disconnected` and `KeepAliveTimeout` give `offline`; `Connected` and `KeepAliveRestored` give `ready`.
- **First connect fails** (no network at start): `error` `connect`, once. rustzap tries again by itself, after 2 s and up to each 60 s, also while pairing. The Go bridge did not.
- **Refused**: `clock`, `outdated` or `banned`. The app and the demo know it, but **rustzap 0.2.0 does not emit it**: a ban and an old client come as `error` `connect`, and nothing tries again until the process starts again. See `helpers/whatsapp/README.md`.
- **Session of a Go bridge**: at the first start rustzap copies the databases to `before-rustzap/`, imports the device and connects with no QR code. `account_busy` (another process has the session) and `import_halted` (the copy or the import stopped) are fatal. After `import_failed` or `import_refused` it asks for a QR code and keeps the history.
- **Process death**: the client restarts it after `min(30 s, 1 s x 2^min(n,5))`, so 2, 4, 8, 16, 30 s. The counter returns to 0 on `ready`. A failed install waits for a manual retry (`core/Bridge.qml:75-83`).
- **Logout here**: only online. Unlink, wipe, `logged_out`, exit 0. The client then starts it again, and it shows a new QR.
- **Logout from the phone**: same, through `events.LoggedOut` (`main.go:487-492`).
- **Expiry**: once a second, messages past their deadline lose content, keys and files; a tombstone with the id stays (`expiry.go`).

## 9. Errors

`{"t":"error","code":"<code>","text":"<detail>"}`. `code` is stable, the app translates it (`lib/Labels.js:143`); `text` is a Go error in English, for the log. Fatal ones add `"fatal":true` and the process exits 1.

Codes emitted: `fatal account_busy import_halted import_failed import_refused connect pair pair_phone pair_phone_number logout send send_file sticker sticker_fav react vote edit revoke delete_for_me star forward forward_some archive pin pin_limit unread mute favorite clear delete_chat set_name set_about set_photo read_only_official read_only_admins read_only_left read_only_cant`.

An `error` has no `chat` or `id`. For a failed send, use the `status` -1 event that comes just before it.
Errors inside other events: `media.error`, `profile.error`, `photo.error`, `player.error`.

There is no command to retry a failed message. (The app must send it again as a new one.)

## 10. What the bridge cannot do

No command exists for: status/stories, channels, communities, starting or answering a call, creating a poll, event or group, group administration, blocking, reporting, sending a location or a contact card, changing the disappearing timer, view-once media, sending a multi-image album as one unit. The UI that seems to offer some of these is described in `whatsapp.md`.

## 11. Correções achadas ao escrever o demo

- `live_location` traz só `lat` e `lon`. `profile.business` é texto (nome verificado); `me.business` é booleano.
- `player.error` não traz `pos` nem `dur`. `stop` dá `ended:false`.
- Menção `@all` tem `jid` e `name` vazios.
- Em grupo, `status` 2 se repete, uma vez por recibo.
- `cleared` não vem para conversa vazia. `chats` não vem quando nenhuma linha mudou.
- O aviso ao vivo `group_description` não tem `value`. `ephemeral` é texto no histórico e número ao vivo.
