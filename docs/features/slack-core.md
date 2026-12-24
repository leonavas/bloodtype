# Slack core: port specification

Source: `/home/leonavas/projects/personal/omaslack` (read-only). The user-facing inventory is in `slack.md`; this file covers what is under the UI.

File references: **W** = `core/Workspace.qml`, **TQ** = `core/Transport.qml`, **T** = `lib/transport.py`, **S** = `Service.qml`, **L** = `login/Login.qml`, **M** = `lib/Model.js`, **MD** = `lib/Mrkdwn.js`, **RD** = `lib/RichDoc.js`, **MK** = `lib/Markup.js`, **U** = `lib/Util.js`, **E** = `lib/Emoji.js`, **D** = `lib/Demo.js`, **BAR** = `lib/Bar.js`, **MB** = `ui/MessageBody.qml`.

Labels:
- **[SEC]** security rule. Keep it.
- **[INV]** invariant that is easy to break.
- **[BUG]** defect or gap in the source. Do not port it as it is.
- **[CHECKED]** run locally for this document (no Slack call). Everything without this label comes from reading the code.

Contents: 1 transport, 2 sign-in, 3 API methods, 4 websocket, 5 state, 6 text, 7 demo, 8 tests, 9 defects, 10 port order.

---

> A seção 1 descreve o transport original do omaslack. A cópia usada aqui difere: ver `helpers/slack/README.md`.

## 1. transport.py

A Python 3 stdlib child process. It owns HTTPS, the websocket, uploads, the keyring calls and private file writes.

### 1.1 Start and stop

| Item | Value | Where |
|---|---|---|
| Command | `python3 -u -I <transport.py>` (`-I` = isolated: no cwd or user site on `sys.path`) **[SEC]** | TQ147 |
| Env | `OMASLACK_UA` = desktop Chrome user agent, one line of printable ASCII; else T computes its own | TQ149, T47-59 |
| UA rule | major = `max(140, 140 + floor((now - 1756771200) / 28 days) - 1)`; the same sum is in U603-608. HTTP, socket and login window must report the same UA | T47, U606 |
| Framing | one JSON object per line, UTF-8, on stdin and stdout. stderr is log text only | T70, T1120 |
| First line | `creds`, before any queued request | TQ47-53 |
| Stop | close stdin: the socket closes and the process exits 0 **[CHECKED]**, or SIGTERM | T1150 |
| Crash | host answers every pending callback `{ok:false, error:"transport exited"}`, reports the socket closed, restarts after 1500 ms | TQ161-178 |

Host duties:
- `id` is a number that increases. Answers come in **any** order.
- `{"id","progress","total"}` lines can come before the answer with the same id. `{"ws":...}` lines have no id.
- **[BUG]** There is no host timeout. An unknown `op` gets **no answer** **[CHECKED]**. A line that is not JSON is ignored. Add a timeout per request in the port.
- **[BUG][CHECKED]** An answer whose text has a lone UTF-16 surrogate (`"\ud83d"` in JSON) cannot be encoded: `emit` raises and the answer is lost. In the socket reader the same case closes the socket.

### 1.2 Operations

`creds`, `cancel`, `ws_open`, `ws_send`, `ws_close` have no answer with an id. All others answer `{"id", "ok", ...}`.

| op | Fields | Answer | Where |
|---|---|---|---|
| `creds` | `token, cookie` | none | T1129 |
| `call` | `method, params, pick?` | `{ok:true, status, body}` or `{ok:false, error, status?}` | T252 |
| `download` | `url, dest, html_ok, reuse, no_clobber, progress, size, slack_images_only` | `{ok, path, mime, cached?}` | T320 |
| `video_frame` | `url, dest, at=1.0, blur=6` | `{ok, path}` | T432 |
| `stream` | `url` | `{ok, url:"http://127.0.0.1:<port>/<secret>/<n>"}` | T554 |
| `post_file` | `url, path` or `data`, `progress` | `{ok, status, text}` (text up to 2000 bytes), or `{ok:false, error:"cancelled", cancelled:true}` | T585 |
| `cancel` | `target` (id of a `post_file` or a `download`) | none | T1138 |
| `multipart` | `method, fields, path, field="file", mime` | `{ok, status, body}` | T638 |
| `login_challenge` | | `{ok, challenge}`: 64 hex chars | T1077 |
| `read_cookie` | `db` | `{ok, cookie}` | T691 |
| `write_private` | `name, text` | `{ok}` | T727 |
| `secret_store` | `team, label, secret` | `{ok}` | T771 |
| `secret_lookup` | `team` | `{ok, secret}` | T779 |
| `secret_clear` | `team` | `{ok}` | T787 |
| `sweep` | `dirs, cap_dir, cap, days` | `{ok, deleted, freed, size}` | T801 |
| `ws_open` | `url, quiet` | `ws` events | T1033 |
| `ws_send` | `data` | none | T1057 |
| `ws_close` | | `ws` event | T1067 |

Unsolicited events: `{"ws":"open"}`, `{"ws":"msg","data":{...}}`, `{"ws":"closed","reason":"..."}`.

### 1.3 `call`

- POST `https://slack.com/api/<method>`, `application/x-www-form-urlencoded`.
- Params: object/array → compact JSON; bool → `true`/`false`; null → dropped; other → string.
- Auth: `Authorization: Bearer <token>`, and `Cookie: d=<cookie>` when there is one (T96). With **both** set, `token` also goes in the form body (T255). An `xoxc-` token needs all three.
- **[INV]** `ok:true` means "HTTP answered with JSON". Slack's own result is `body.ok`. The host checks both (W269-278).
- `pick`: `{"members":["id","profile.image_72"]}` reduces each item of that list to those fields.
- Retry, inside the transport: at most 8 tries and 3 network failures (wait 1.5 s × n). HTTP 429 waits `Retry-After`, clamped to 1..30 s, off the worker thread. Then `ratelimited`. A stale kept-alive connection is also reopened once per try (T166).
- **[BUG]** These retries also apply to writes. After a network failure `chat.postMessage` can post twice; no `client_msg_id` is sent. In the port: do not retry writes automatically, or send an idempotency id.
- Errors: `network: <text>`, `ratelimited`, `http <n>` (body was not JSON).
- HTTP timeout 40 s; connections idle for more than 50 s are not reused (T117).

### 1.4 `download`

- At most 6 hops. **[SEC]** `download_host` (T82) runs before cache reuse and at **every** hop: `https` only, no userinfo, port absent or 443, no control character, space or backslash.
- **[SEC]** Credentials are added again per hop and only for `slack.com` / `*.slack.com` (T77). A redirect to a CDN loses them.
- **[SEC]** `slack_images_only`: every hop must be in `slack.com`, `slack-edge.com`, `slack-imgs.com`.
- `reuse`: a non-empty `dest` is touched (mtime = last use) and returned with `cached:true`.
- **[SEC]** Staging is a private `mkstemp` file (`.omaslack-*.part`, 0600) in the target directory, then `os.replace`. A sender's filename can never select an existing sibling.
- `no_clobber` (save to Downloads): `name (1).ext`, reserved with O_EXCL (T571).
- `progress`: one line at most each 0.2 s; `total` is 0 when not known.
- A body that ends too early is never kept: fewer bytes than `content-length`, no final chunk, or, with neither, fewer bytes than `size` (the size from Slack). Three tries (after 1.5 s and 3 s), then the error `cut`.
- Errors: `http <n>`, `cut`, `html` (a login page came instead of the file; `html_ok` permits it for real HTML files), `redirects`, or validation text such as `ValueError: ...` **[CHECKED]**.
- `cancel` closes the socket of the download, also when no bytes come, and deletes the partial file. Answer: `{ok:false, error:"cancelled", cancelled:true}`. The host waits for it: a file that was complete just before still answers `ok`.
- **[SEC]** `dest` is **not** limited by the transport. The host must make the name safe: W2633 replaces `/` and control characters and keeps the last 80 chars; W2709-2710 also replaces a name that is only dots.

### 1.5 Other file operations

- `video_frame`: needs `ffmpeg`. Reads the first 8 MiB, and the `moov` index at the end of the file up to 24 MiB. Errors: `no ffmpeg`, `index too far`, `no frame`.
- `stream`: a loopback HTTP server for a media player. **[SEC]** Random secret in the path, compared with `hmac.compare_digest`; `Range` is forwarded; only a fixed list of response headers passes (T485).
- `post_file`: raw POST of the bytes to the upload URL. `cancel` stops it at the next slice.
- `multipart`: reads the whole file into memory. Not affected by `cancel`.
- `sweep`: **[SEC]** acts only strictly under `$XDG_CACHE_HOME/omaslack`; any other directory gives `not the cache` **[CHECKED]**. Deletes files not used for `days`, then the least recently used until under `cap`. Files written in the last hour are not removed for the cap, and files in use (`held`) are never removed.
- `write_private`: **[SEC]** base name only, no leading dot (`bad name` otherwise **[CHECKED]**); directory 0700 and file 0600 **[CHECKED]**; `mkstemp`, fsync, rename. **[INV]** It runs in the stdin loop, so two saves land in order.

### 1.6 Pools

`call` → api (6 threads); `download`, `video_frame`, `stream` → files (6); `post_file`, `multipart` → up (3); others → misc (2) (T1094, T1118). API calls never wait for files, and neither waits for a keyring prompt.

### 1.7 Websocket

- **[SEC]** `ws_open` accepts only `wss` + a Slack host, because the token is in the URL. The host checks the same rule before the call (W1065). A different host gives `closed` with `connect: not a slack.com socket` **[CHECKED]**.
- Handshake: TLS, `Origin: https://app.slack.com`, UA, `d` cookie; handshake response limited to 64 KiB.
- After 30 s without data it sends `{"id":n,"type":"ping"}`; after 95 s it closes (T61, T1011). Protocol pings are answered with pongs. Fragmented messages are joined.
- `quiet` (a list) drops those types and also **every message without a string `type`** (T1000). That includes the replies to `typing`/`ping`. Without `quiet`, all messages pass.
- No reconnection in the transport. The host does it (4.1).

Types dropped by `quiet` (TQ32-40, 42 types). The port can ignore them:
`pong`, `desktop_notification`, `reconnect_url`, `accounts_changed`, `file_shared`, `file_public`, `file_unshared`, `file_change`, `file_created`, `file_deleted`, `file_comment_added`, `file_comment_edited`, `file_comment_deleted`, `member_joined_channel`, `member_left_channel`, `channel_history_changed`, `group_history_changed`, `im_history_changed`, `user_huddle_changed`, `sh_room_join`, `sh_room_leave`, `sh_room_update`, `huddle_updated`, `subteam_created`, `subteam_updated`, `subteam_members_changed`, `subteam_self_added`, `subteam_self_removed`, `apps_changed`, `apps_installed`, `apps_uninstalled`, `commands_changed`, `bot_added`, `bot_changed`, `team_profile_change`, `team_profile_reorder`, `team_profile_delete`, `user_read_only_channels`, `draft_create`, `draft_update`, `draft_delete`, `drafts_updated`.

**[INV]** `desktop_notification` is dropped on purpose. Notifications come from the app's own rules (5.8).

### 1.8 Gaps in the transport **[BUG]**

- No limit on websocket frame length, JSON body size, gzip expansion or download size.
- `Sec-WebSocket-Accept` is not verified.
- `video_frame`, `stream`, `post_file` do not call `download_host`. They do use TLS, and credentials still go only to Slack hosts.

### 1.9 Verdict: reuse

**Yes, `transport.py` can run unmodified as a child of a non-QML app.** It uses only stdin, stdout and environment; it was driven from a plain script for this document **[CHECKED]**.

- **One process per workspace.** `creds`, the socket (`ws["cur"]`) and the stream server are global to the process. Do not share one between workspaces.
- **Plus one utility process** without credentials for keyring, accounts and login (S939). `auth.test` probes use short-lived processes (S941).
- **[INV]** The names are fixed to `omaslack`: `$XDG_CONFIG_HOME/omaslack`, `$XDG_CACHE_HOME/omaslack`, `$XDG_RUNTIME_DIR/omaslack` (or `$XDG_DATA_HOME/omaslack`), and the keyring attribute `application=omaslack`. An unmodified copy **shares sessions with the plugin**, and a sign-out in one deletes the other's keyring entry.
- `XDG_*` overrides on the child move the directories but not the keyring attribute. An override of `XDG_RUNTIME_DIR` can break `secret-tool` when `DBUS_SESSION_BUS_ADDRESS` is not set.
- Recommended: vendor a copy with one change, the application name from an environment variable, plus fixes for the surrogate case and for write retries. License: Apache-2.0, keep `LICENSE` and `NOTICE`.

---

## 2. Sign-in, accounts, sign-out

### 2.1 Web login window

`login/Login.qml` runs as its own process (S863-886):

```
unset QTWEBENGINE_DISABLE_SANDBOX
<qml> Login.qml -- <profileDir> <knownTeamIds,csv> <lang> <workspace|""> <cacheDir> <userAgent> <challenge>
```

- `<qml>`: first of `qml6` on PATH, `/usr/lib/qt6/bin/qml`, `qml` on PATH. Needs `qt6-webengine` and `qt6-declarative`.
- Env: `QT_FORCE_STDERR_LOGGING=1`. **[SEC]** `QTWEBENGINE_DISABLE_SANDBOX` must be **absent**: any value turns the Chromium sandbox off (S839).
- `profileDir` = `<runDir or dataDir>/webview` (S833), in the runtime dir so the cookies are never on disk. `cacheDir` = `<cache>/webview` (S835).
- **[INV]** `read_cookie` accepts only a database strictly under `<run or data dir>/omaslack/webview`. The profile must be there.

Flow:
1. `login_challenge` → 64 hex. **[SEC]** Fresh for each attempt. If it fails, sign-in does not start.
2. Start the window. Read lines from **both** stdout and stderr (S843-844).
3. `SLACKQS-STATUS <text>` → progress text.
4. `SLACKQS-RESULT <challenge> {"token":"xoxc-...","team":"T..."}` → `U.loginResult` (U424). **[SEC]** Token `^xox[a-z]-[A-Za-z0-9-]+$`, up to 4096 chars; team `^T[A-Z0-9]+$`; the challenge must match; the first valid result uses up the challenge; accepted only while the process runs (S899). Never log this line.
5. The window quits by itself 1200 ms after the result, so Chromium can write the cookies.
6. After exit: `read_cookie {db: <profile>/Cookies}` → the `d` cookie → `checkSession` (2.2) → `addAccount` → `shareCookie`.
7. 2 s after exit: delete the web caches, keep the cookies and storage (S855-861). A second sign-in then skips the password.

Exit codes 0, 1, 15, 143 without a result are a cancel, not an error (S917). `cancelLogin` sends SIGTERM (S888). **[INV]** Each async step compares `_loginAttempt`; a late answer from a cancelled attempt is dropped.

Inside the window:
- Start URL (L44): with a workspace `https://<ws>.slack.com/sign_in_with_password`; else, with known teams, `https://slack.com/signin`; else `https://app.slack.com/client`.
- The token comes from `localStorage.localConfig_v2`, read only on origin `https://app.slack.com`. It is read each second. Known teams are skipped: the window takes the team in the URL if it is not known, else the only unknown one; with more than one, it waits for the user to open one.
- **[BUG]** The host passes **all** accounts as known, expired ones included (S871). By reading, a sign-in to renew an expired workspace never gives a result, or takes another new workspace. In the port, leave the expired teams out of `<knownTeamIds>`; `Login.qml` does not need a change.
- `slack://` navigations are rejected and opened in the web client (L96-104). Popups: only http(s), in the same view.
- **[SEC]** Page console output is discarded (L92), so page JavaScript cannot write a result line. The challenge is never given to the page.
- **[SEC]** The challenge is in the process arguments, so other local processes can read it. It protects against log and page spoofing, not against local malware.

**Verdict: `Login.qml` can be reused unmodified.** It needs only Qt, not Quickshell. The host needs a process launcher, the line parser above, and `read_cookie` from transport.py. The profile name inside is `omaslack` (cosmetic).

### 2.2 Token sign-in and check

`checkSession(token, cookie)` (S971):
- Token must start with `xox`. `xoxc-` needs the `d` cookie (`xoxd-...`). `xoxp-` works alone and uses `rtm.connect`.
- `auth.test` with a temporary transport. Success gives `team_id`, `team`, `user_id`, `url` (domain = first label of the host).
- `invalid_auth` / `not_authed` → "check the token and the cookie".

`shareCookie(team, cookie)` (S951). **[INV]** The `d` cookie is one per browser. A new sign-in replaces it and the old one stops working for the other workspaces. For each other `xoxc-` account: `auth.test` with its token + the new cookie; update that account only when the answer has the **same `team_id`**.

### 2.3 Storage

- `accounts.json` in `$XDG_CONFIG_HOME/omaslack` (dir 0700, file 0600), written with `write_private`:
  `{"accounts":[{"teamId","domain","name","userId","icon","vault":"keyring"}]}`
- Secrets: one keyring entry per workspace, through `secret-tool store --label "Omaslack: <name>" application omaslack team <teamId>`. Secret = `{"token","cookie"}`. **[SEC]** Secrets go only through stdin/stdout, never argv. `team` must be ASCII alphanumeric. Timeout 120 s, because the unlock prompt can be open.
- Without a keyring, `token` and `cookie` stay in `accounts.json` and `vault` is absent. After the first refusal the keyring is not tried again in that run (S184).
- Order (S242-275): keyring first, then `accounts.json` without the secrets that the keyring took.
- **[INV]** An entry that cannot be read keeps `vault:"keyring"` in the file and marks the workspace expired (`expired[team]="keyring"`). It is not deleted, so the next run can try again (S213-237).

### 2.4 Settings

`settings.json` in the config dir, saved 600 ms after a change (S122-134). Core keys: `active` (team), and `teams[<teamId>]` = `{lastConv, collapsed, drafts, sentLog, emojiFrecency}`. **[INV]** `setTeamSetting` ignores a team that is signed out, so a late draft save does not bring it back (S161).

Global keys that the core reads: `emojiStyle` ("slack"/"system"), `previewImages`, `skinTone`, `sidebarAvatars`, notification keys (5.8).

### 2.5 Session expired

An API error in `invalid_auth`, `not_authed`, `token_revoked`, `token_expired`, `account_inactive` (W244) sets `authError` once, reports the workspace expired and stops socket reconnection (W1117). The account and its cache stay.

### 2.6 Sign out (S304-320)

Local only; nothing is revoked at Slack. Steps: mark signed out (no more cache saves) → remove from accounts → `secret_clear` → remove `settings.teams[team]` → delete `team-<id>.json`, `team-<id>-msgs.json`, `files/<id>`. With the last account, also delete the web profile and web cache.
**[SEC]** Before any delete, the team id must match `^[A-Z0-9]+$`.

### 2.7 Environment variables

`SLACKQS_DEMO=1`, `SLACKQS_READONLY=1` (only the methods in W249-253 reach Slack; notifications are off), `SLACKQS_OPEN`, `SLACKQS_UPDATE_DEV`, `LANG`, `XDG_*`.

---

## 3. Slack API methods

101 distinct methods, 99 with `call` and 2 with `multipart`. "R" = read, "W" = write.

### 3.1 Common rules

- `api(method, params, ok, fail)` (W255): read-only gate → demo → transport. Without a `fail` callback the error is only logged.
- `paginate` (W281): `cursor` from `response_metadata.next_cursor`, one page after another.
- Rate limiting: only in the transport (1.3). The host reduces load with debounce timers (4.4), "asked once" keys (`_asked`, W434) and freshness windows.
- Errors to text: `errorText` (W300-335), 29 codes in two languages; else the code with `_` as spaces. `network*` → "No connection to Slack."
- **[INV]** Optimistic pattern: change the state, call, on error restore the old value and show a toast. The table marks it "optimistic".

### 3.2 Start-up order (W600-631)

`auth.test` → in parallel: socket, `users.list`, `users.conversations`, `users.channelSections.list` + `stars.list`, `client.counts`, `client.userBoot`, `users.prefs.get`, `users.getPresence` + `dnd.info`, `team.info`. Next tick: `emoji.list`, `commands.list`, `saved.list`, `users.priority.list`, `subscriptions.thread.getView`, `chat.scheduledMessages.list`. After 5 s: `conversations.list`. The cache is on screen before all of this. When `auth.test` fails with an error that is not an auth error: retry every 15 s.

### 3.3 Session, team, people

| Method | Args | When | Result | Where |
|---|---|---|---|---|
| `auth.test` R | | start; sign-in check; cookie sharing | `me`, `team` (domain from `url`) | W600, S955, S977 |
| `team.info` R | | start | team name and icon (`image_132`, `88`, `68`) | W614 |
| `users.list` R | `limit 200`, pick `userFields` (W637) | start, hourly, socket up when last pass > 10 min ago | paged; `users`, `handles`. First pass draws per page, later passes once at the end | W652 |
| `users.info` R | `user` | unknown id (once); open DM; profile; `user_invalidated`; after profile save | `applyUser` | W440, W1817, W3487, W3523 |
| `users.getPresence` R | none, or `user` | own: start, `manual_presence_change` (`manual_away` → `away`). Others: open DM, profile, poll (up to 40 DM partners, one each 300 ms, only when no socket presence) | `presence[uid]` | W919, W1694, W1819, W3529 |
| `users.setPresence` W | `presence: away\|auto` | set away/active; `/away` | optimistic; `auto` also sends `tickle` | W3457 |
| `users.profile.set` W | `profile` = JSON | status: `status_text` (≤100), `status_emoji` (with colons), `status_expiration` (0 = none), optimistic. Profile: given fields | | W3478, W3486 |
| `users.setPhoto` W | **multipart**, field `image` | profile photo; then `users.profile.set`, `users.info` | | W3491 |
| `users.priority.list` R | | start | `users: {group:[ids]}` → `vips` | W1024 |
| `users.priority.add` / `users.priority.remove` W | `user` | VIP toggle | optimistic | W3538 |
| `users.admin.inviteBulk` W | `invites` JSON `[{email,type:"regular",mode:"manual"}]`, `source:"invite_modal"`, `mode:"manual"`, `restricted`, `ultra_restricted`, `email_password_policy_enabled` = false, `channels` + `channel_ids` csv, `custom_message` | invite people | per-email errors from `invites`, `errors`, `failures` | W3546 |
| `users.admin.invite` W | `email, channels, custom_message` | only when inviteBulk answers `unknown_method`, one per email | | W3561 |
| `bots.info` R | `bot` | message whose app has no name/icon; once per session | `bots[id]` | W516 |
| `apps.profile.get` R | `app` | app panel, after `bots.info` | `appInfos[appId]` | W562 |

### 3.4 Conversations

| Method | Args | When | Result | Where |
|---|---|---|---|---|
| `users.conversations` R | `types: public_channel,private_channel,mpim,im`, `exclude_archived:false`, `limit 200` | start; joined/created/unknown-open events | paged; `convs`. At the end, members not seen are removed. `is_user_deleted` DMs go to `goneDms`, unless open. `properties.is_dormant` → `dormant` | W666 |
| `conversations.list` R | `types: public_channel`, `exclude_archived:false`, `limit 1000`, pick | 5 s after start; not again for 6 h | paged; `directory` sorted by name | W1037 |
| `conversations.info` R | `channel`, `include_num_members?` | unknown id (once); unread id not in `convs` (adopt, W795); open; details | `convs`, `_others` or directory | W442, W795, W1772, W1806, W3123, W3226, `ui/SearchOverlay.qml:782` |
| `conversations.members` R | `channel, limit 200` | member list | paged list of ids | W3234 |
| `conversations.open` W | `users` csv, `return_im:true` | DM not known. `is_im`/`is_mpim` absent in the answer → `conversations.info` | adds `convs`, `openIms`, `counts` | W3112 |
| `conversations.close` W | `channel` | close DM | leaves `openIms` | W3179 |
| `conversations.create` W | `name` (normalized), `is_private` | create; then optional purpose and section | `convs`, opens it | W3132 |
| `conversations.join` W | `channel` | join from preview | guest → member | W3145 |
| `conversations.leave` W | `channel` | leave | `forget` | W3158 |
| `conversations.invite` W | `channel, users` csv | add people | | W3238 |
| `conversations.kick` W | `channel, user` | remove person | | W3242 |
| `conversations.rename` W | `channel, name` (normalized) | rename | `convs` | W3204 |
| `conversations.setTopic` W | `channel, topic` | edit, `/topic` | local topic is stored escaped | W3212 |
| `conversations.setPurpose` W | `channel, purpose` | create, edit | same | W3137, W3219 |
| `conversations.archive` / `conversations.unarchive` W | `channel` | | `archived` | W3183 |
| `conversations.delete` W | `channel` | | `forget` | W3191 |
| `conversations.convertToPrivate` W | `channel` | | `kind:"private"` | W3195 |
| `admin.roles.entity.listAssignments` R | `entity_id` | channel managers | users with role `Rl0A` | W3249 |
| `admin.roles.addAssignments` / `admin.roles.removeAssignments` W | `role_id:"Rl0A", entity_id, entity_ids, user_ids` | manager toggle | | W3256 |

### 3.5 Messages, threads, reactions

| Method | Args | When | Result | Where |
|---|---|---|---|---|
| `conversations.history` R | newest page: `channel, limit 60` | open, 60 s poll (5 s without socket), after socket up | `mergePage` (5.5) | W1887 |
| | older: `+ latest: <first ts>` | scroll up | `upsertMany(keep)`; `noOlder` when the page is short and `has_more` is not true | W1912 |
| | around: `latest: ts, inclusive`; then `oldest: ts` | jump to message | `detached` unless the second page is short | W1928, W1930 |
| | newer: `oldest: <last ts>` | scroll down while detached | clears `detached` on a short page | W1954 |
| | `limit 1` | last-message preview | `lastMsgs` | W226 |
| | `oldest: lastRead, limit 5` | unread preview | `unreadPreviews` | W3727 |
| | `oldest: after, limit 20` | socket is down and counts moved | notifications only | W3811 |
| | span or single message | search context, inline search, Later, Activity | `oneMsgs` or callback | W3626, W3643, W3645, W3685, `ui/SearchOverlay.qml:767` |
| `conversations.replies` R | `channel, ts, limit 200` | open thread, polls | paged; `replies["conv/ts"]` | W1995 |
| | `oldest: lastRead, limit 20` | unread thread without its new replies, max 8 threads | `threadsView` | W2061 |
| | `ts` + `oldest=latest=ts, inclusive, limit 2`; or `limit 200` | one reply; search context | callback | W3680, W3636 |
| `chat.postMessage` W | `channel, text` (escaped), `blocks` JSON, `thread_ts?`, `reply_broadcast?` | send. On `invalid_blocks`, `invalid_blocks_format`, `invalid_arguments`: again without `blocks` | optimistic (5.6) | W2235, W2238 |
| `chat.update` W | `channel, ts, text, blocks` | edit; same fallback with `blocks:"[]"` | optimistic | W2344, W2347 |
| `chat.delete` W | `channel, ts` | delete | optimistic, restored on error | W2355 |
| `chat.deleteAttachment` W | `channel, ts, attachment` | remove link preview | optimistic | W2371 |
| `chat.meMessage` W | `channel, text` | `/me` outside a thread | then history poll | W2426 |
| `chat.command` W | `channel, command, disp, text, thread_ts?` | slash command not handled locally | `response` first line → toast; error restores text | W2479 |
| `chat.scheduleMessage` W | `channel, text, blocks, post_at` (string, seconds), `thread_ts?` | schedule | reload list; error restores text | W2276 |
| `chat.scheduledMessages.list` R | `limit 100` | start, after changes | `scheduled` (first 100 only) | W2282 |
| `chat.deleteScheduledMessage` W | `channel, scheduled_message_id` | cancel | reload | W2288 |
| `chat.refreshUnfurl` W | `channel, ts, entity_id` | refresh on a work object | answer comes as `message_changed` | W2954 |
| `chat.attachmentAction` W | see 6.6 | legacy button | | W2966 |
| `blocks.actions` W | see 6.6 | Block Kit action | | W2949 |
| `reactions.add` / `reactions.remove` W | `channel, timestamp, name` | toggle | optimistic; `already_reacted`, `no_reaction` ignored; else resync | W2400 |
| `reactions.get` R | `channel, timestamp, full?` | resync; "is this message mine?" when the event has no `item_user` | | W1435, W2403 |
| `pins.list` R | `channel` | open, pin events | `pins[conv]`, newest first | W3023 |
| `pins.add` / `pins.remove` W | `channel, timestamp` | toggle | optimistic `pinnedTo` | W3015 |
| `conversations.mark` W | `channel, ts` | read, mark unread (`tsBefore(ts)`), mark all | 5.7 | W2133, W2142, W2156 |
| `subscriptions.thread.getView` R | `limit 10, current_ts?` | start, thread events (800 ms), Threads view | max 3 pages; `threadsView`, `total_unread_replies` | W2079 |
| `subscriptions.thread.mark` W | `channel, thread_ts, ts, read:1` | thread on screen | 5.7 | W2034 |
| `subscriptions.thread.add` / `subscriptions.thread.remove` W | `channel, thread_ts` | follow toggle | optimistic `subscribed` | W3058 |

### 3.6 Sidebar, preferences, own state

| Method | Args | When | Result | Where |
|---|---|---|---|---|
| `client.counts` R | | start, socket up, 60 s (15 s without socket), 400 ms after many events | `counts`, `threads`, `activityCounts` (`activity_v2`) | W745 |
| `client.userBoot` R | | start; section move error | `is_open` → `openIms`; prefs; team prefs, plan, date, enterprise | W730 |
| `users.channelSections.list` R | | start, section and star events | `sections`: `id,type,name,emoji,next,ids,hidden` | W702 |
| `users.channelSections.create` W | `name, emoji?` | | reload | W3358 |
| `users.channelSections.set` W | `channel_section_id, next_channel_section_id` (+ `name, emoji`) | move, rename. **[INV]** always send the current `next` on rename, or the section moves | optimistic, reload | W3327, W3343, W3372 |
| `users.channelSections.delete` W | `channel_section_id` | | optimistic | W3390 |
| `users.channelSections.channels.bulkUpdate` W | `insert` / `remove`: JSON `[{channel_section_id, channel_ids}]` | move a conversation | optimistic | W3314 |
| `stars.list` R | `limit 200` | with sections | paged; `stars` (conversations) + `fileStars` | W716 |
| `stars.add` / `stars.remove` W | `channel` or `file` | star | optimistic | W2874, W3292, W3301 |
| `users.prefs.get` R | none | start, socket up, `pref_change` | `prefs`, `globalNotify`, `rawPrefs` | W807 |
| | `prefs` csv: `frecency` + 7 quick-reaction names (W834) | socket up, frecency events | `emojiFrecency`, `quickPrefs` | W852 |
| | none | before a notification write | read-modify-write | W3268 |
| `users.prefs.set` W | `name, value` | `all_notifications_prefs` (whole JSON), `muted_channels` (csv, only if it exists), `sidebar_behavior`, `channel_sections` | optimistic | W3276, W3280, W3447, W3448 |
| `dnd.info` R | none, or `user` | own: start, each minute, `dnd_updated`. Others: open DM, profile | `dnd`, `othersDnd` | W927, W1818, W3530 |
| `dnd.teamInfo` R | `users` csv (≤50 DM partners) | each minute | `othersDnd` | W1716 |
| `dnd.setSnooze` W | `num_minutes` | pause | `dnd.info` | W3464 |
| `dnd.endSnooze` / `dnd.endDnd` W | | resume: snooze by the user / scheduled DND | `dnd.info` | W3469 |
| `emoji.list` R | | start, `emoji_changed` (2 s) | `customEmoji`, `emojiAliases` (max 4 alias hops) | W969 |
| `emoji.add` W | **multipart** `mode:"data", name`, field `image` | add emoji | reload | W3515 |
| `commands.list` R | | start | list or map → `commands` | W990 |
| `saved.list` R | `limit 100` | start, Later view, after change | paged; only `message` + `in_progress` | W1009 |
| `saved.add` / `saved.delete` W | `item_type:"message", item_id, ts` | Later toggle | optimistic | W3038 |
| `reminders.add` W | `text` (permalink), `time` (epoch) | remind me | | W3050 |

**[BUG]** `setNotify` reads and writes the full `all_notifications_prefs`. A change from another client between the two calls is lost. The Slack API gives no better way in this code; keep the window short.

### 3.7 Search, Activity, files, admin

| Method | Args | When | Result | Where |
|---|---|---|---|---|
| `search.messages` R | `query, sort (timestamp\|score), sort_dir:desc, count 20, page, highlight:true` | search, 300 ms debounce. No hit on page 1 → once more with `*` | hits; `thread_ts` parsed from `permalink`; marks U+E000/U+E001 | W3569 |
| `search.inline` R | `query, channel, count 20, page 1` | exactly one `in:` and no other modifier | references only; messages from memory, then one history span, then one by one | W3593 |
| `search.files` R | `query` (+ ` from:<@me>`), `sort, sort_dir, count 50, page` | Files search; same `*` retry | `fileSearch`; answers for an old query are dropped | W2845 |
| `activity.feed` R | `types, mode:"chrono_v1", limit 20, archive_only:false, unread_only, priority_only:false, is_activity_inbox:true, cursor?` | Activity view | references; messages by `fetchOne` | W3697 |
| `activity.markRead` W | `type, key, ts, feed_ts` | | | W3704 |
| `activity.markUnread` W | `entries: [{type,key,ts,feed_ts}]` | | | W3705 |
| `files.list` R | `count 100, page, user?` | Files view | `fileLists[all\|mine]`; skips `tombstone`, `hidden_by_limit` | W2794 |
| `files.info` R | `file` | half-known file (`stub`), up to 5 tries, 3 s × n | replaces the file everywhere | W467 |
| `files.getUploadURLExternal` W | `filename, length, snippet_type?` | upload step 1 | `upload_url, file_id` | W2530 |
| `files.completeUploadExternal` W | `files` JSON `[{id,title}]`, `channel_id, initial_comment?, thread_ts?` | step 3 | 5.6 | W2558 |
| `files.share` W | `file, channel` | forward a message with files, one after another | | W3080 |
| `admin.apps.requests.list` R | `team_id` or `enterprise_id` (id starts with E), `app_ids, limit 1000, reason, cursor?` | app install approval; max 10 pages | finds the request by id | W2987 |
| `admin.apps.approve` / `admin.apps.restrict` W | `team_id/enterprise_id, request_id, reason, user_scopes?, bot_scopes?` | approve / deny | | W3005 |

Activity types (`ui/ActivityList.qml:36-41`): mentions = `at_user, at_user_group, at_channel, at_everyone, keyword, unjoined_channel_mention`; all = mentions + `thread_v2, message_reaction, bot_dm_bundle, dm, internal_channel_invite, external_channel_invite`.
Entry → reference (`ActivityList.qml:104`): default from `item.message` (`channel, ts, thread_ts, author_user_id`); `dm` → `bundle_info.payload.dm_entry.latest_message.channel` + `feed_ts`; `thread_v2` → `payload.thread_entry` (`channel_id, latest_ts, thread_ts, unread_msg_count`); `bot_dm_bundle` → `payload.message` + `unread_count`. Entries without conversation or ts are dropped.

---

## 4. Websocket

### 4.1 Connection (W1071-1118)

- With a cookie: `client.getWebSocketURL` → `primary_websocket_url` + query `token, sync_desync=1, slack_client=desktop, start_args=<fixed string, W1085>, no_query_on_subscribe=1, flannel=3, lazy_channels=1, gateway_server=<routing_context>, batch_presence_aware=1`. On error, or a URL that is not Slack: `rtm.connect`.
- Without a cookie (`xoxp-`): `rtm.connect` (R) directly, use its `url`.
- **[SEC]** The URL contains the token. Never log it. Check `wss` + Slack host first.
- **[BUG]** When `rtm.connect` gives a URL that is not Slack, nothing starts a retry (W1077).
- Socket up: counts, prefs, emoji use, refresh of the open view, `users.list` when old.
- Socket down: backoff 2 s, doubled to 120 s; back to 2 s when the socket lasted more than 60 s.
- There is no event replay. Lost events come back through counts + polls (5.8 for notifications).

### 4.2 Events handled (W1188-1303): 55 types and one prefix

| Event | Effect |
|---|---|
| `hello` | subscribe presence |
| `goodbye` | close the socket (reconnects) |
| `message` | 4.3 |
| `reaction_added`, `reaction_removed` | update reactions everywhere; if added by another person to **my** message: reaction feed + notification |
| `presence_change` | `users[]` or `user` → `presence`; sets `presenceLive` (stops presence polls) |
| `manual_presence_change` | reload own presence and DND |
| `user_typing` | typing until now + 6 s; ignored for threads and for me |
| `channel_marked`, `group_marked`, `im_marked`, `mpim_marked` | `lastRead = ts`; unread from `unread_count_display`, else `latest > lastRead`; mentions from `mention_count_display`; counts reload |
| `badge_counts_updated` | counts reload |
| `thread_marked`, `thread_subscribed`, `thread_unsubscribed`, `update_thread_state` | counts + threads reload |
| `dnd_updated` | `dnd.info` |
| `dnd_updated_user` | `othersDnd[user]` from `dnd_status` |
| `pref_change` | by `name`: `all_notifications_prefs`, `muted_channels` → prefs reload; `sidebar_behavior`, `channel_sections`, `enable_slackbot_view` → `rawPrefs`; quick-reaction names → `quickPrefs`; `emoji_use`, `frecency` → emoji use reload |
| `search_frecency` | `value == "updated"` → emoji use reload |
| `team_pref_change` | only `admin_customized_quick_reactions` |
| `channel_joined`, `group_joined`, `im_created`, `mpim_joined`, `channel_created` | full `users.conversations` |
| `im_open`, `mpim_open`, `group_open` | add to `openIms`; unknown → reload |
| `im_close`, `mpim_close`, `group_close` | remove from `openIms` |
| `channel_left`, `group_left` | `member = false` |
| `channel_rename`, `group_rename` | parse `e.channel` |
| `channel_archive`, `group_archive`, `channel_unarchive`, `group_unarchive` | `archived` |
| `channel_deleted`, `group_deleted` | `forget` |
| `user_change`, `user_status_changed`, `user_profile_changed`, `team_join` | `applyUser(e.user)` |
| `user_invalidated` | ask `users.info` again |
| `emoji_changed` | emoji reload |
| `star_added`, `star_removed` | sections + stars reload |
| `pin_added`, `pin_removed` | `pins.list` for the conversation |
| `view_opened`, `dialog_opened` | within 15 s of an action here: toast "open it in Slack" (modals are not supported) |
| `channel_section*` (prefix, default case) | sections reload |

**[BUG]** `channel_created` reloads all conversations each time someone creates a public channel. In a big workspace, debounce it.

### 4.3 `message` event (W1327-1409)

By `subtype`:
- `message_changed`: replace the message everywhere, keep `ephemeral`. When the new one is a tombstone: keep thread and reactions, clear the rest.
- `message_deleted`: `deleted_ts`. A thread parent with replies becomes a tombstone; else removed everywhere. Counts reload.
- `message_replied`: only thread fields of the parent (`replyCount, latestReply, replyUsers, subscribed`).
- Other, including `thread_broadcast`, `file_share`, `bot_message`, `me_message`, joins:
  1. Parse. `is_ephemeral` → `ephemeral`; without `ts` it gets a local one. Subtype `ephemeral` is drawn muted.
  2. Clear the author's typing state.
  3. Reply (`thread_ts != ts`): insert in the loaded thread, remove the pending copy, update the parent count (5.6), update `threadsView`, mark read if the thread is in front.
  4. Not a reply, or `thread_broadcast`: `lastMsgs`, and the history when loaded and not `detached`.
  5. From another person, not ephemeral, not a reply: local count change (5.7).
  6. From another person, not ephemeral: notification rules (5.8).
  7. Counts reload in 400 ms.

### 4.4 Messages sent, timers

Sent: `presence_sub` `{ids}` (me + open DM partners that are not bots, ≤100, only when the set changed, W1145); `typing` `{id, channel, thread_ts?}` at most every 3 s (W1176); `tickle` `{id}` every 240 s while live, not away and the computer was used in the last 600 s (W1162-1173), which keeps "auto" presence active; `ping` (transport).

| Timer | Value |
|---|---|
| counts / threads / sections / emoji debounce | 400 / 800 / 800 / 2000 ms (W1322) |
| mark-read debounce | 600 ms |
| counts poll | 60 s live, 15 s down |
| open conversation + thread poll | 60 s live, 5 s down; only when in the foreground |
| minute tick | own DND, others' DND, presence, status expiry, DND windows |
| `users.list` | 1 h |
| history flash after jump | 2.2 s |
| cache save | 20 s after a change |

---

## 5. State model

### 5.1 General rules

- **[INV][SEC]** Maps whose keys come from Slack have no prototype (`Object.create(null)`, U626-637). In a typed port, use a real hash map.
- **[INV]** Messages are never changed in place: `patch` makes a copy (M253). Views compare by identity, and `mergePage` keeps the old object when nothing changed (`same`, M388).
- Revision counters (`usersRev`, `convsRev`, ...) move at most once per event-loop turn (`bump`, W343). In the port: one dirty set per frame.
- Expensive derived data (sidebar) stops while the window is not visible (W136).

### 5.2 Entities

**User** (M12-47): `id, name` (display → real → handle → "?"), `handle, real, display, bot, botId, appId, deleted, avatar` (72), `avatar192, avatar512, photo, title, email, phone, tzOffset, tzLabel, guest, admin, statusEmoji, statusText, statusExp, statusUnicode, statusUrl`. **[INV]** Fields absent in the new data keep their old value. A status with `exp` in the past does not exist (M50).

**Conversation** (M66-87): `id, kind` (`im|mpim|private|channel`), `name, user` (DM partner), `ext, archived, general, member, topic, purpose, created, creator, numMembers, updated` (ms), `userDeleted, dormant, guest` (preview of a channel you did not join; removed when you leave it, never cached). Topic and purpose text is Slack-escaped.
Labels (M105): DM = person name, "(you)" for self; group DM = names from `mpdm-a--b--me-1` without me, sorted, joined with ", ".

**File** (M138-180): `id, name, title, thumb` (720 → 480 → 360 → `url_private`), `w, h, full, permalink, download` (empty when external), `size, filetype, prettyType, mimetype, external, image, mode, stub, preview, lines, linesMore, poster, posterW, posterH, duration`. In lists also `user, created, updated, viewed, readtime, externalUrl, kind`; times in ms are converted to seconds.
`stub`: `file_access == "check_file_info"`, or no mimetype and no filetype → `files.info`.

**Message** (M196-244): `ts` (string, the key), `user, botName, botIcon, botIconOld, botEmoji, botId, appId, subtype, text, blocks, attachments, files, replyCount, threadTs, latestReply, replyUsers, replyUsersCount, reactions [{name,users,count}], edited, pinnedTo, subscribed, lastRead, topic, purpose, name, old_name, inviter, ephemeral, hidden, tombstone`. Local only: `pending`, `broadcast`, `_replyCount`.
- `edited` is null when the edit is in the same second as `ts` (M227).
- Tombstone: subtype `tombstone`, or hidden + USLACKBOT + thread parent + exact text "This message was deleted." (M239).
- **[INV]** A reaction's `count` can be larger than `users.length`.
- Attachments: a link preview shows only when its URL is in `text` or in a block that is not `context` (M184).

**Author** (M298): person → profile name; app → message `username`/icon → bot profile → bot user → `bots.info`. `profile` is a user id or `bot:<id>`.
**Mine** (M261): `user == me` and subtype empty, `thread_broadcast`, `file_share` or `me_message`.

**Other state** (W45-123): `counts[conv] {latest,lastRead,unread,mentions}`, `threads {unread,mentions}`, `activityCounts`, `sections`, `stars`, `openIms`, `goneDms`, `prefs[conv] {muted,desktop}`, `globalNotify`, `histories[conv] {msgs,noOlder,loading,detached,error}`, `fromCache`, `replies["conv/ts"] {msgs,loading}`, `pins`, `newLines[conv]`, `threadsView {list,total,loaded,loading}`, `saved`, `savedItems`, `vips`, `presence`, `othersDnd`, `typing`, `directory`, `drafts`, `sentLog`, `reactionFeed`, `unreadPreviews`, `oneMsgs`, `localFiles`, `downloads`, `blockPicks`; navigation `current, view, thread, backStack (50), forwardStack, recents (30)`.

### 5.3 Timestamps

- **[INV]** `ts` is a string identity. Never convert it to a number and back. Compare as number, then as string (U27).
- `nowTs` makes local ids. `tsBefore` = 1 µs less, for "mark unread". `latest`/`oldest` are exclusive unless `inclusive`.
- A port can parse `sec.micro` into an `i64` of microseconds for order and keep the string for the API.

### 5.4 Lists for the view

`messageRows` (M403-444): day divider on a new local day; "New" line above the first message after `newLines[conv]`; header when the author changes, after 300 s, on a day/New/pinned/tombstone/broadcast boundary. Joins and leaves of one day fold into one row; one with reactions stays alone. `sameAuthor` M267-275 (an app that changes its name starts a new group).

### 5.5 History merge

- `upsert` (M315): binary insert by ts, replaces the same ts. `upsertMany` (M330): one merge for a page.
- `mergePage(loaded, page, isNewest)` (M361): the page **replaces** its own span (missing = deleted), older messages stay, pending and ephemeral stay.
- Cached messages are only a placeholder: the first page replaces them, and cached messages older than the page are dropped so no gap appears (W1894-1897).
- `detached`: the loaded span does not reach the present (after a jump). Live messages are not added; scroll down loads newer pages.
- Memory (W1544-1580): last 10 conversations full, up to 30 with one page, others dropped; 20 threads; 500 single messages; 1000 local file paths. Never drop the open one, one that is loading, or one with a pending/ephemeral message.

**[BUG][CHECKED]** Gaps and losses in this design:
1. More than 60 messages while the socket is down: the newest page does not touch the loaded span, and the two are joined with **no gap mark**.
2. A `poll` on a `detached` history keeps the old span but sets `detached:false` (W1898-1900). Live messages are then appended after a hole. `open()` on a detached conversation has the same result (W1800, W1886).
3. A socket message that arrives while a newest-page request is in flight is dropped when the answer comes, because `mergePage` removes messages newer than the page.

Port: keep a **list of spans** per conversation, each with `reaches_start` / `reaches_end`; merge only when they overlap; and keep messages that the socket added after the request started.

### 5.6 Sending

**Text** (W2192-2244)
1. A first `/` + non-space → slash command (below). With files → upload.
2. Local message: `pending`, `ts = nowTs()`.
3. `chat.postMessage`. Answer → remove local, insert real, update parent count, `sentLog` (50), mark read.
4. Error → remove local, toast "Not sent", put the text back in the composer **only if it is empty** (`restoreText`).

The socket echo can come before or after the answer: both upsert on the same `ts`. The echo also removes pending copies with the same user and text.
**[BUG]** Two identical fast sends: the first echo removes both pending copies. Pending rows are also matched by text, which fails when Slack changes the text. Use a local id, and `client_msg_id` if it is confirmed to work.
**[BUG]** Fast text sends are independent calls on 6 threads. Order is not guaranteed; the outbox only exists for uploads (W2246). In the port, use one queue per conversation + thread for everything.

**countReply** (W2303) **[INV]** One reply is reported three times (answer, `message`, `message_replied`). Count it only when its ts is newer than `latestReply`.

**Uploads** (W2493-2613)
1. Pending message with one card per file (`upload:<localTs>:<i>` progress keys). It takes its place in the outbox at once.
2. For each file: `files.getUploadURLExternal` → `post_file`. Cancel is possible until step 3.
3. When all are done and it is at the head of the queue: `files.completeUploadExternal`. Some failed → send the others + toast. All failed → restore text.
4. The local message stays until a real message has one of the file ids. Poll each 5 s; release the queue after 10 s; drop the local after 60 s.
Snippet: text as `data` with `snippet_type`, name from title + extension (U731). Composer limit: 10 files.

**Edit** (W2330): no call when nothing changed; empty text → delete. **Forward** (W3071): text → permalink (Slack unfurls it); files → `files.share`.

**Slash commands** (W2411): unknown name (when the list is loaded) → toast + restore. Local: `/shrug`, `/me` (not in a thread), `/away` (toggle), `/active`, `/status`, `/dnd` (minutes, h, d, off; also Portuguese words), `/topic`, `/open` and `/join` (known channel), `/msg` and `/dm`. Others → `chat.command`. A leading space sends the text as it is.

### 5.7 Unread, mentions, read marks

- `client.counts` is the truth. Events only move the local copy until the next reload.
- Local step for a message from another person (W1392): `latest = ts`; if not in front: `unread = true`, and `mentions + 1` for a DM/group DM or a mention.
- "In front" = current conversation, view `conv`, window focused.
- Badges (M733): DMs = `max(1, mentions)` per unread DM, not for deleted users; mentions = channel mentions + thread mentions; `channels` = unread and not quiet; total = mentions + dms. Quiet (M95) = muted, or own level `mentions`, `mentions_dms`, `nothing`. Muted DMs do not exist.
- The bar module has more detail (BAR40-190): separate DM and channel badges, modes `Unread | Mentions | All unread | None`, snoozed workspaces, threads. Scheduled DND is not "muted".

**markRead(conv, onlyIfNewer)** (W2119) **[INV]**
- Never for a guest preview or a channel where you are not a member.
- ts = the newest loaded real message, but never older than `counts.latest`: marking behind it would make the rest unread. When only cached messages are loaded and there is no `counts.latest`, do nothing.
- Local first, then `conversations.mark`. No rollback on error; the next counts correct it.
- When: open while focused, focus comes back, newest page arrives, message arrives in front (600 ms debounce), after a send.

`markUnread` (W2151): `conversations.mark` at `tsBefore(ts)` + New line. The New line is set at open from `lastRead` and stays until the next open.
`markThread` (W2030): once per newer ts, only when the thread is open, loaded, focused and has replies.
**[BUG]** `_threadMarked` is set before the call and not cleared on error, so a failed mark is not tried again for that ts.

### 5.8 Notifications

Decision for a message (W1589-1618), in order. Stop at the first "no":
1. Notifications off, or own DND active → no.
2. Conversation unknown → no. System message (join, topic, ...) → no.
3. In front (conversation, or the open thread) → no.
4. DM or group DM → **yes**.
5. Reply in a followed thread → yes, but in a muted channel only with a mention.
6. Muted channel → only with a **direct** mention (`<@me>`; not `@here`).
7. Own level `nothing` → no.
8. Level = own, else global. Not `everything` and no mention → no.
9. Reply that is not a mention and not `thread_broadcast` → no.

Own and ephemeral messages never notify. Global level `nothing` works as "mentions".
Reaction to my message (W1445): off/DND/in front/muted/level `nothing` → no; else yes.
Mention (MD930): `<@me>`, `<!here>`, `<!channel>`, `<!everyone>` in `text`. **[BUG]** User groups and highlight keywords are not detected.

Delivery (S1019-1079): one per `team|conv|ts|reaction`, last 200 remembered; sound at most each 1500 ms; title = author + " · #channel" + "(thread)" + workspace name when there is more than one; body = message or "New message" when the preview is off. Click opens the conversation at that ts or thread.
**[SEC]** The body is markup made by our code: only `<b> <i> <s>`, all message text escaped (BAR `notificationHtml`). Pass all values as argv after `--`, never in a shell string.

Socket down (W3791-3816): counts are polled every 15 s; for each conversation whose `latest` moved, get up to 20 messages and use the same rules. The first counts after start only set the base, so old messages do not notify. Thread replies are missed in this mode.

### 5.9 Threads, Later, Activity, sections

- Threads view (W2071): max 3 pages of 10; unread first, then newest. `newCount` = replies after `last_read`. Slack's `latest_replies` can be late: known live replies are merged in, and up to 8 unread threads are completed with `conversations.replies`. A reload asked during a load runs again after.
- `fetchReplies` (W1983): keeps pending and ephemeral; the parent's `replyCount` is set to 0 in the thread list so it has no thread footer.
- Follow state: parent `subscribed`, else presence in the threads view.
- Reaction feed (W3742): 20 items, 24 h; removed when the conversation is read.
- Sidebar (M521-667): sections in Slack's order; a conversation is in exactly one. Claim order: own sections, Starred, user groups; then the defaults (`channels`, `direct_messages`, `recent_apps`, `slack_connect`). Muted channels go to "Silenced" (collapsed at first).
  - Not shown: archived, guest, not a member, deleted users, `USEARCH`, `UCHANNELEXPERT`, and Slackbot when the new Slackbot is on.
  - Filters per section (M706-729): `all`, `active` (not dormant for 30 days), `hid` (unread), `mentions`. The current one, unread ones, and ones with a draft always stay.
  - A collapsed section still shows the current, mentioned and unread conversations.
  - `sidebar_behavior` values: `hide_inactive_channels`, `hide_read_channels`, `show_mentions_only`, `hide_read_channels_unless_starred` (custom per section, paid plan).
- **[BUG]** `renameSection` drops `hidden` from the local copy until the reload (W3369).

### 5.10 Presence, DND, typing

- Presence is only for me and open DM partners. `presence_sub` through the socket; else polls.
- Own pause: `snooze_enabled` → `{until: snooze_endtime, snooze:true}`; else inside `next_dnd_start_ts..end_ts` → `{until, snooze:false}` (W926). `snooze` decides `dnd.endSnooze` or `dnd.endDnd`.
- **[INV]** Status and DND end by the clock without any event. The minute tick redraws them (W958, W1667).

### 5.11 Drafts

- Local only; Slack's server drafts are not used. Key `conv` or `conv/threadTs`. Value = box markup (6.4). Saved 500 ms after typing, in `settings.teams[team].drafts`. Attached files are not saved.
- **[INV]** Underline has no markup, so a draft loses it. A port can store the document as JSON.

### 5.12 Caches and files

| Path | Content | Rule |
|---|---|---|
| `<runDir>/team-<id>.json` (else cache dir) | `{v:2, me, team, users, convs, sections, stars, openIms, emoji, aliases, directory, bots, appInfos, hideInactive}` | no guests; when a revision moved, or after 10 min |
| `<runDir>/team-<id>-msgs.json` | `{v:2, recents, msgs}`: last 50 messages of the 10 latest conversations | no pending, ephemeral or detached; empty fields removed |
| `<cache>/files/<team>/<md5(url)[0:16]>-<name>` | downloaded files; `...-cover.jpg` for videos | `reuse` |
| `<cache>/files/avatars/<md5(url)>.<ext>` | photos | a new photo has a new URL |
| `<cache>/paste/` | pasted images | |

- **[SEC]** Messages are kept in `$XDG_RUNTIME_DIR` (tmpfs), not on disk; mode 0600. **[BUG]** The plugin runs `chmod` **after** the first write (W3857). Create the file with 0600 in the port.
- Sweep at start and daily: 7 days without use, then 500 MB (W1049).
- **[SEC]** A download that permits only Slack images uses its own request key, so it cannot join a request that may follow redirects to other hosts (W2627).

### 5.13 Links and opening files

- `slackqs://user/<id>` and `slackqs://channel/<id>` are internal links from the renderer.
- Slack links (U306): `https://<ws>.slack.com/archives/<C>/p<16 digits>?thread_ts=`, `https://app.slack.com/client/<T|E>/<C>[/thread/<C>-<ts>]`, `slack://channel|user|open?team=&id=&message=`. They open here only when that workspace is signed in (S1192).
- **[SEC]** Only `http`, `https` and `mailto` leave the app (S1221). **[SEC][CHECKED]** The **parser does not filter schemes**: `<javascript:alert(1)|hi>` becomes a link part with that URL. The opener is the only guard. In the port, filter in both places.
- **[SEC]** `openLocal` (W2759): a file with an executable extension or mode opens its **folder**, not the file.
- **[SEC]** Remote images: `previewHost` (U410) accepts only plain `https` hosts; with "preview images" off, only Slack hosts load (MB46-66).

---

## 6. Text

### 6.1 Port the output as a tree

The source makes Qt HTML strings. Do not copy that. Make typed nodes:

```
Part   = Text{inlines, muted, jumbo} | Quote | Code{text} | Header{level} | Section{text, sub, fields, accessory}
       | Context{bits} | Actions{controls} | Input{label, hint, optional, control} | Divider
       | Image{url,w,h,title,alt,bytes} | Video{title,url,thumb} | Table{rows,align,header} | Attachment{...}
Inline = Run{text, bold, italic, underline, strike, code} | Link{url, children} | User{id} | Conv{id}
       | Group{id,label} | Broadcast{range} | Emoji{name|glyph|url} | Date | Color{value} | LineBreak
```

Order in `render` (MD831): `huddle_thread` → fixed text; system subtypes → sentence, muted; else blocks; when blocks have no visible text → mrkdwn of `text`; then attachments. Only-emoji messages (≤ 23 emoji, ≤ 400 chars, no files; E325) are "jumbo" (× 1.9). `me_message` is italic; ephemeral is muted.
Names of users and channels are looked up at draw time; an unknown id causes one `users.info` / `conversations.info`.

### 6.2 mrkdwn (MD135-279)

- Split on ` ``` `; an unpaired last fence is plain text. Lines that start with `>` or `&gt;` make a quote; consecutive ones join.
- Inline: `<...>` tokens first, then `` `code` ``, then `*bold*`, `_italic_`, `~strike~`. A marker opens only when the char before is not alphanumeric and the next is not space; it closes only when the char before is not space and the next is not alphanumeric (MD184, MD209).
- Tokens: `<@U|label>`, `<#C|label>`, `<!here|channel|everyone>`, `<!subteam^S|label>`, `<!date^epoch^format|fallback>`, `<mailto:..>`, `<url|label>` (the label keeps formatting).
- **[INV]** Unescape `&lt; &gt; &amp;` exactly **once**, `&amp;` last, and only after tokens are found.
- Date tokens (MD169): `{date_num} {date} {date_long} {date_short} {date_pretty} {date_short_pretty} {date_long_pretty} {day_divider_pretty} {time} {time_secs} {ago}`.
- `:name:` and `:name::skin-tone-N:` → emoji; unknown names stay text.
- Search highlight marks U+E000/U+E001 → highlight in results; removed in link titles.

### 6.3 rich_text, Block Kit, markdown, attachments

- rich_text (MD293-391): blocks `rich_text_section`, `rich_text_list` (`style, indent` 0..8, `offset`), `rich_text_quote`, `rich_text_preformatted`. Inlines `text, link, user, channel, usergroup, broadcast, emoji` (`unicode`, `skin_tone`), `date, color, attachment_mention`. Markers: 1. a. i. and • ◦ ▪ by `indent % 3`.
- **[SEC]** `color` is used only when it matches `^#[0-9a-fA-F]{3,8}$`.
- Blocks (MD509): `rich_text, section, header, context, actions, input, divider, image, video, file, markdown, table`. Unknown types are skipped.
- `markdown` block (MD615): headings, lists, tasks, fences, tables, rules, `**` `*` `~~`, links.
- Attachments (MD706): color (`good/warning/danger` or 6 hex digits), pretext, service, author, title, blocks → text → `message_blocks` → fallback, fields, image, thumb, footer, legacy actions; shared messages (`is_msg_unfurl`, `is_share`) with author, channel, files, thread.
- Work objects (MD750): `work_object_entity.layouts.expanded` draws a card in place of the attachment. A button that is also in the attachment's blocks uses that block's id.
- `systemText` (MD789) subtypes, `channel_*` and `group_*`: `channel_topic`/`group_topic`, `channel_purpose`/`group_purpose`, `channel_name`/`group_name`, `channel_join`/`group_join`, `channel_leave`/`group_leave`, `channel_archive`/`group_archive`, `channel_unarchive`/`group_unarchive`, `channel_convert_to_private`, `channel_convert_to_public`, `pinned_item`.
- `flat` (MD857): one line for previews: blocks → text → first attachment → file names.
- **[BUG]** No limit on nesting or size of blocks. `mrkdwn` emphasis is recursive. Set a depth and a length limit in the port.

### 6.4 Composer document (RD, MK)

Document = lines `{k: p|q|ul|ol|pre, n: indent, cells}`; cell = `{c: char, f: marks "biuxc", l: link, a: atom}`. Atoms: `emoji, user, channel, group, broadcast`; one atom object shared by all its cells. Documents are values; undo keeps up to 100 copies; typing within 1.2 s is one step.
**[INV]** A cell is a UTF-16 unit in the source. In a UTF-8 language, pick one position unit for editor and document, and test with emoji and combining marks.
**[INV]** An edit never cuts an atom: ranges grow to its edges (RD156).

Port: with an own editor widget, `applyDiff` (RD652), `normalize` and `inPlace` are not needed. They exist because Qt changes the text first. Port `replace, insertText, insertAtom, slice, formatAt, autoformat, toggleMark, toggleKind, setLink, marksAt, indent, refs`.

`autoformat` (RD696) runs after a typed character: closing `* _ ~ \``, ` ``` ` in and out of a code block, `> `, `- `, `* `, `1. ` at the line start, `:emoji:`. Undo first removes only the formatting.

### 6.5 Document → Slack

- `refs`: typed `@here/@channel/@everyone` and `#known-channel` become atoms. Not in code or links. Typed `@name` is not converted.
- `toBlocks` (RD298) → one `rich_text` block: blank first/last lines removed; same-kind lines join with `\n`; lists split by kind and indent; `offset` continues numbering; bare URLs → `link`; `:emoji:` → `emoji`.
- `toMarkup` (RD366) → box markup; `Markup.escape` (MK17) → the `text` param. **[SEC]** Escape all `& < >` except valid references (`REF`, MK10), so typed text cannot make a token of another form. A person can still type `<!channel>` or `<@U1>` on purpose.
- Both `text` and `blocks` are always sent. `text` feeds notifications and search on other clients.
- Edit: load from `rich_text` blocks; else from `text`; compare `toBlocks` with the start to find "no change".
- Paste: own copied cells when the clipboard text is the same; in code as plain text; else markup is parsed.

### 6.6 Block Kit interactions

Controls (MD428): `button, workflow_button, overflow, datepicker, timepicker, datetimepicker, checkboxes, radio_buttons, plain_text_input, email_text_input, url_text_input, number_input`, selects (`static, users, conversations, channels`, and `multi_`). Not supported here, opens the message in the browser: `external_select`, multi static select, `rich_text_input`, `file_input`.

`blocks.actions` (W2927): `actions:[{action_id, block_id, type, action_ts, text?, value?, style?, selected_…}]`, `container:{type:"message", message_ts, channel_id, is_ephemeral}`, `client_token:"web-<ms>"`, `state?`, `service_id` = bot id, `app_id`.

Field per control (MB478-575): `selected_option`, `selected_options`, `selected_user(s)`, `selected_channel(s)`, `selected_conversation(s)`, `selected_date` (`YYYY-MM-DD`), `selected_time` (`HH:MM`), `selected_date_time` (epoch), `value`.
- **[INV]** Send the app's original option object, found by `value`; not the parsed one.
- `state.values[block_id][action_id]` has every input of the message, changed or `initial_*` (W2901). Typed text waits for a button, or for Enter when `dispatch_action` is true.
- A `confirm` object shows a dialog first. Buttons with `url` open the URL and send no action.
- The result comes as `message_changed`, an ephemeral message, or `view_opened` (not supported).

Legacy: `chat.attachmentAction` with `payload` JSON `{actions:[{id,name,value,type}], attachment_id, callback_id, channel_id, is_ephemeral, thread_ts, message_ts, prompt_app_install:false}`, `client_token, service_id, app_id, bot_user_id`.
App approval: `callback_id = whitelist_<app>_<Ar…request>_<team>` → own dialog (W2973).

### 6.7 Emoji

`EmojiData.js` (1928 lines, MIT data) → generate a table. `resolve` E90: standard (+ tone) → alias → custom. A custom emoji cannot replace a standard name. Pictures: Slack CDN URL from the code points (E77), or the system font. Frequent (E268): Slack's `frecency` counts + local ones. **[INV]** `frecency` is never written: the web client overwrites it each minute. Quick reactions (W898): user prefs → admin prefs → ✅ 👀 🙌.

---

## 7. Demo mode

`SLACKQS_DEMO=1` (S204): accounts `T0DEMO` (Acme) and `T0SIDE` (Side Projects), me `U0ME`, no network, socket shown as up. Calls go to `Demo.respond(method, params, me, team)` (D406); unknown methods answer `{ok:true}`. Data changes in memory (post, mark, open, create).
Content: people with SVG photos, apps, channels, private, DMs, group DM, unread and mentions, a muted channel (`C0ALERTS`), sections, stars, threads, reactions, attachments, files, saved, VIPs, DND, commands, custom emoji.
`Demo.events("reaction"|"message", team, me)` (D369) gives socket events, played 420 ms apart (W1127).
Not covered: pagination, errors, 429, edits and deletes from others, Block Kit state.

**As fixtures.** The JS files run in Node when `.pragma` is removed and `.import` is resolved **[CHECKED]**:

```js
import fs from 'fs'; import vm from 'vm'
const cache = {}
export function load(name) {            // load('Demo.js')
  if (cache[name]) return cache[name]
  const deps = {}
  const src = fs.readFileSync(`${LIB}/${name}`, 'utf8').replace(/^\.pragma.*$/m, '')
    .replace(/^\.import\s+"([^"]+)"\s+as\s+(\w+)$/mg, (_, f, a) => { deps[a] = load(f); return '' })
  const ctx = vm.createContext({ console, encodeURIComponent, decodeURIComponent, ...deps })
  vm.runInContext(src, ctx, { filename: name })
  return cache[name] = ctx
}
```

`load('Demo.js').respond('conversations.history', {channel:'C0ENG'}, 'U0ME', 'T0DEMO')` returns real Slack-shaped JSON. Write one JSON file per team + method + params. **[INV]** Timestamps are relative to load time (D11): fix `Date.now` in the context, and move the ts values to "now" when the demo starts. Photos are `data:image/svg+xml` URLs: convert them, or permit `data:` only in demo mode.

---

## 8. Tests and conformance vectors

`tests/run-security.sh` runs `tests/security_regression.py` in a bubblewrap sandbox. Only security tests exist.

| Test | Vector for the port |
|---|---|
| `test_existing_final_and_part_survive` (46) | a failed download does not change an existing file or `.part` |
| `test_parallel_same_filename_uses_independent_staging` (55) | two downloads with one name |
| `test_error_and_redirect_limit_clean_only_owned_temporary` (68) | cleanup |
| `test_reject_ambiguous_authority_before_request_or_cache_reuse` (77) | bad URLs, also with a cache hit |
| `test_preview_redirect_cannot_leave_allowed_hosts` (86) | redirect allowlist |
| `test_allowed_cdn_redirect_drops_credentials` (94) | credentials per hop |
| `test_external_preview_when_enabled_has_no_credentials` (107) | external hosts |
| `test_login_challenge_is_fresh_csprng` (113) | challenge |
| `test_qml_policies_login_lifecycle_and_notification_argv` (129) | `previewHost`, `loginResult`, replay, cancel, stale results, notification argv |

There are **no** tests for Model, Mrkdwn, Markup, RichDoc or the store. Generate them: run the JS with the loader above and record input → output for
- `Markup.blocks`, `Markup.escape`, `Markup.markup`; `RichDoc.toBlocks(fromMarkup(s))` and `toMarkup` (on a sample, `toBlocks(fromMarkup(s))` was equal to `Markup.blocks(s)` and the markup came back the same **[CHECKED]**);
- `RichDoc.autoformat`, `toggleMark`, `replace` as edit scripts;
- `Mrkdwn.flat` and `systemText` (plain text, no HTML, directly comparable);
- `Mrkdwn.render`: compare structure and text, not HTML;
- `Model.sidebar`, `messageRows`, `mergePage`, `upsertMany`, `attention`; `Util.parseSlackLink`, `permalink`, `cmpTs`, `rank`.

Do not record the behavior of the defects in section 9 as correct.

---

## 9. Defects and limits of the source

| # | Item | Section |
|---|---|---|
| 1 | History gaps, false "present", dropped live message | 5.5 |
| 2 | Automatic retry of writes can post twice | 1.3 |
| 3 | Text sends can change order; pending matched by text | 5.6 |
| 4 | Lone surrogate loses an answer or closes the socket | 1.1 |
| 5 | No request timeout; unknown op gives no answer | 1.1 |
| 6 | No size limits (socket, JSON, gzip, download, block depth) | 1.8, 6.3 |
| 7 | Link scheme filter only in the opener | 5.13 |
| 8 | Failed thread mark not retried | 5.7 |
| 9 | Keywords and user groups do not notify; thread replies missed while the socket is down | 5.8 |
| 10 | Notification preferences: lost update between clients | 3.6 |
| 11 | Socket: no retry after a bad `rtm.connect` URL | 4.1 |
| 12 | Modals, dialogs, external selects not supported | 6.6 |
| 13 | Private cache mode set after the first write | 5.12 |
| 14 | An expired workspace cannot be renewed in the login window | 2.1 |

Not known from the code: most `client.*`, `activity.*`, `saved.*`, `search.inline`, `users.priority.*`, `users.channelSections.*`, `subscriptions.thread.*`, `chat.command` and `blocks.actions` calls are internal web-client methods with no public contract. Their response shapes here are only what the code reads.

---

## 10. Port order

1. Transport client + accounts + login. Test: sign in, `auth.test`, socket `hello`.
2. Store: users, conversations, counts, history spans, `message` events. Demo fixtures first.
3. mrkdwn/rich_text tree + flat text.
4. Send queue, composer document, drafts.
5. Threads, reactions, read marks, notifications.
6. Sidebar and sections, presence, DND, preferences.
7. Files, uploads, media, cache.
8. Search, Activity, Later, admin, Block Kit actions.

For the shared inbox with WhatsApp, the common shape is: account, conversation (`kind, label, latest, unread, mentions, muted`), message (`id, order key, author, parts, reactions, reply info, state`), and events. Keep Slack-only data (sections, threads view, Block Kit, prefs) behind the Slack module.
