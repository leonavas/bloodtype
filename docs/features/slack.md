# Slack feature inventory (omaslack 1.3.3)

Source: `/home/leonavas/projects/personal/omaslack` at commit `ba8fc8f`, read file by file. One row is one testable behavior.

- **Source** is relative to the omaslack root. `ui/` files are written without the folder when the file is in `ui/` (`Rail.qml:10` is `ui/Rail.qml:10`).
- **Core** is the function or property that the UI calls. `ws` is `core/Workspace.qml`, `app` is `Service.qml`. The API and state internals are documented separately.
- UI strings are quoted in English. Each one also has a pt-BR text at the same line.
- Durations are in ms, sizes in px at zoom 1.0. `s(n)` in the source scales a size by zoom.

## Areas

| Area | Rows | IDs |
|---|---|---|
| Login and accounts | 33 | S-001 to S-033 |
| Account expiry and sign out | 10 | S-034 to S-043 |
| Window, launch and scratchpad | 20 | S-044 to S-063 |
| Window shell and layout | 21 | S-064 to S-084 |
| Rail | 41 | S-085 to S-125 |
| Rail cards | 5 | S-126 to S-130 |
| Sidebar | 43 | S-131 to S-173 |
| Sidebar menus | 39 | S-174 to S-212 |
| Top bar and history | 7 | S-213 to S-219 |
| Conversation | 39 | S-220 to S-258 |
| Message list | 14 | S-259 to S-272 |
| Message item | 27 | S-273 to S-299 |
| Message toolbar and menu | 32 | S-300 to S-331 |
| Reactions | 3 | S-332 to S-334 |
| Rich text and message body | 21 | S-335 to S-355 |
| Block Kit | 31 | S-356 to S-386 |
| Attachments and link previews | 12 | S-387 to S-398 |
| Work objects | 9 | S-399 to S-407 |
| Snippets | 9 | S-408 to S-416 |
| Media viewer | 24 | S-417 to S-440 |
| Threads | 17 | S-441 to S-457 |
| Composer | 65 | S-458 to S-522 |
| Autocomplete | 7 | S-523 to S-529 |
| Emoji picker and emoji | 16 | S-530 to S-545 |
| Search | 29 | S-546 to S-574 |
| Files | 33 | S-575 to S-607 |
| Downloads | 5 | S-608 to S-612 |
| DMs | 15 | S-613 to S-627 |
| Activity | 19 | S-628 to S-646 |
| Later | 15 | S-647 to S-661 |
| Drafts | 10 | S-662 to S-671 |
| Profile | 25 | S-672 to S-696 |
| Channel details | 29 | S-697 to S-725 |
| Dialogs | 75 | S-726 to S-800 |
| Preferences | 26 | S-801 to S-826 |
| Status, pause and presence | 48 | S-827 to S-874 |
| Shortcuts | 40 | S-875 to S-914 |
| Notifications | 11 | S-915 to S-925 |
| Bar widget | 47 | S-926 to S-972 |
| Bar hover card | 24 | S-973 to S-996 |
| Bar menu | 26 | S-997 to S-1022 |
| Links and IPC | 15 | S-1023 to S-1037 |
| Updater | 13 | S-1038 to S-1050 |
| i18n and formats | 16 | S-1051 to S-1066 |
| Theme and motion | 7 | S-1067 to S-1073 |
| Shared controls | 24 | S-1074 to S-1097 |
| Data, cache and environment | 10 | S-1098 to S-1107 |
| Known gaps | 5 | S-1108 to S-1112 |
| **Total** | **1112** | |

## Login and accounts

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-001 | Sign in with Slack | "Sign in with Slack" opens a separate QtWebEngine window with its own profile in the runtime dir. Status text "Sign in to Slack in the window that opened…". Only one sign-in can run at a time | Service.qml:863 | app.startLogin(workspace) |
| S-002 | One-time sign-in challenge | A 64-hex challenge is made before the window starts and the result line must carry it. On failure: "Couldn't securely start sign-in. Try again." | Service.qml:873 | Transport.loginChallenge, U.loginResult |
| S-003 | Known teams passed to sign-in | The ids of the workspaces already added go to the sign-in window, so a new workspace is recognized as the new one | Service.qml:871 | app.accounts |
| S-004 | Cancel sign-in | Stops the window (SIGTERM) or clears the state if it did not start; late results are ignored by attempt number | Service.qml:888 | app.cancelLogin |
| S-005 | Missing web engine | Error text tells the user to install qt6-webengine or sign in with a token | Service.qml:906 | app.loginError |
| S-006 | Sign-in window crash | "The sign-in window closed unexpectedly (exit N)." Exit codes 0, 1, 15 and 143 stay silent | Service.qml:917 | app.loginExited |
| S-007 | Session check after sign-in | Status "Checking the session…", then reads the `d` cookie from the profile and calls auth.test. No cookie: "Signed in, but the session cookie wasn't saved. Try again." | Service.qml:920 | Transport.readCookie, app.checkSession |
| S-008 | Token validation: prefix | A token not starting with `xox` is refused: "The token starts with xoxc- or xoxp-." | Service.qml:974 | app.checkSession |
| S-009 | Token validation: cookie | `xoxc-` without a cookie is refused: "A xoxc- token needs the d cookie (xoxd-…)." `xoxp-` needs no cookie | Service.qml:975 | app.checkSession |
| S-010 | Token refused by Slack | invalid_auth or not_authed: "Slack refused: check the token and the cookie."; others: "Couldn't sign in: <error>" | Service.qml:982 | app.checkSession |
| S-011 | Add or replace a workspace | An existing team is replaced in the same position, a new one goes last; it becomes the current workspace | Service.qml:288 | app.addAccount |
| S-012 | Cookie shared after new sign-in | The new `d` cookie is tested with each other `xoxc-` workspace and saved where it works, and that workspace leaves the expired state | Service.qml:951 | app.shareCookie |
| S-013 | Credentials in keyring | Token and cookie are stored per workspace in the Secret Service; accounts.json only has `vault: "keyring"`. Without a keyring they stay in accounts.json, mode 600 | Service.qml:242 | Transport.secretStore, app.writeAccounts |
| S-014 | Sign-in cache purge | 2000 ms after the sign-in window closes its web caches are deleted; cookies stay until logout so the next sign-in skips the password | Service.qml:855 | app.purgeWebCache |
| S-015 | Sign-in window size and title | Separate window 540 x 800, background #1a1d21, title "Sign in to Slack" | login/Login.qml:18 | app.startLogin |
| S-016 | Sign-in start page | With a workspace name: `https://<ws>.slack.com/sign_in_with_password`. Else `slack.com/signin` if other workspaces exist, or `app.slack.com/client` for the first one | login/Login.qml:44 | Login.startUrl |
| S-017 | Chrome user agent | The window says it is a current desktop Chrome, never older than the engine; client hints match | login/Login.qml:54 | U.chromeUa |
| S-018 | slack:// intercepted | A link to the desktop app is stopped and the same team opens in the web client | login/Login.qml:98 | Login.onNavigationRequested |
| S-019 | Popups in place | A new-window request opens in the same view, only http(s) | login/Login.qml:108 | Login.onNewWindowRequested |
| S-020 | Redirect page skipped | `/ssb/redirect` goes on to the web client link | login/Login.qml:117 | Login.onUrlChanged |
| S-021 | Sign-in status lines | "Reading the session…" on the client page; "The page didn't load: <error>" on load failure. Both show in the login page | login/Login.qml:122, 125 | app.loginLine |
| S-022 | Session capture | Polls localStorage each 1000 ms, takes only a team not already added (the one in the URL, or the only new one), then quits after 1200 ms | login/Login.qml:132, 157 | app.loginLine |
| S-023 | Login page | Shown in the panel when no account exists: Slack logo 52 px, "Sign in to Slack" 30 px bold, text "Slack's sign-in page opens in a window. Your session stays on this computer." Column max 400 px, scrolls if short | LoginView.qml:27 | app.signedIn |
| S-024 | Workspace field | Optional "your-workspace.slack.com (optional)"; protocol, `.slack.com` and paths are removed; Enter signs in | LoginView.qml:96, 221 | app.startLogin |
| S-025 | Sign in button | Primary, full width. Text "Waiting for Slack…" and disabled while a sign-in runs | LoginView.qml:105 | app.startLogin |
| S-026 | Cancel button | Small button, only while a sign-in runs | LoginView.qml:125 | app.cancelLogin |
| S-027 | Login error text | Red centered text below the button | LoginView.qml:134 | app.loginError |
| S-028 | Token form toggle | Link "Sign in with a token" / "Hide the token form"; underlined and link color on hover; opening it focuses the token field | LoginView.qml:148, 20 | LoginView.showToken |
| S-029 | Token field | Password echo, placeholder "xoxc-… / xoxp-…"; Enter goes to the cookie field | LoginView.qml:169 | none |
| S-030 | Cookie field | Password echo, placeholder "d cookie: xoxd-… (only for xoxc tokens)"; Enter submits | LoginView.qml:177 | none |
| S-031 | Sign in with the token | Disabled while busy or with an empty token; on success clears both fields; error in red under the help text | LoginView.qml:185, 227 | app.checkSession |
| S-032 | Token help text | Explains where xoxc and xoxp tokens come from | LoginView.qml:192 | none |
| S-033 | Add a workspace dialog | Same page in a 560 px dialog, title "Add a workspace"; closes itself when the new workspace is in | DlgAddWorkspace.qml:5, LoginView.qml:22 | app.addAccount |

## Account expiry and sign out

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-034 | Expired session | A workspace whose token stops working is marked expired and shows the sign-in screen for it | Service.qml:376 | app.sessionExpired, ws.authFailed |
| S-035 | Keyring unreadable | Locked or deleted keyring entry marks the workspace expired with reason "keyring", which wins over a later Slack refusal | Service.qml:232 | app.unlockAccounts |
| S-036 | Sign out scope | Removes keyring entry, account row, cached files, team cache, drafts, sent log, last conversation and collapsed state. Nothing is revoked at Slack | Service.qml:304 | app.signOut |
| S-037 | Sign out of current workspace | The first remaining workspace becomes current | Service.qml:310 | app.signOut |
| S-038 | Sign out of last workspace | Also deletes the sign-in browser profile and its cache | Service.qml:318 | app.signOut |
| S-039 | Switch workspace | Sets the current team and remembers it for the next start (`active`) | Service.qml:322 | app.switchTo |
| S-040 | Cycle workspaces | Next or previous with wrap-around; no action with fewer than 2 | Service.qml:327 | app.switchBy |
| S-041 | Restore on start | Restores the last active workspace, and per workspace the last conversation, collapsed sections, drafts and sent log | Service.qml:146, 354 | app.startUp, ws.open(noHistory) |
| S-042 | Expired notice | Yellow card per expired workspace: "The session for <name> expired. Sign in again." or "… couldn't be read from the system keyring. Sign in again." | LoginView.qml:69 | app.expired |
| S-043 | Sign out confirmation | Dialog "Sign out of <name>?" with text that the app forgets the session, drafts and cached files and that the browser stays signed in; red "Sign out" button | Rail.qml:374, Sidebar.qml:269 | app.signOut |

## Window, launch and scratchpad

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-044 | Show window | Opens it, or brings it to the active Hyprland workspace, then focuses it after 150 ms | Service.qml:448, 742 | app.showWindow |
| S-045 | Toggle window | Closed: open. Focused and hideMode "Special workspace": park. Otherwise: show and focus | Service.qml:461 | app.toggleWindow |
| S-046 | Never hide mode | With hideMode "Never hide" a toggle on the focused window only shows it again | Service.qml:463 | app.toggleWindow |
| S-047 | Close window keeps app alive | Closing unmaps the window; counting and notifications go on | Service.qml:459 | app.hideWindow |
| S-048 | Park | Moves the window silently to `special:<name>`; if it is parked and the special workspace is shown, toggles the special workspace off | Service.qml:597 | app.park |
| S-049 | Open in Scratchpad | With `openInSpecial`, the window is born in the special workspace through a one-time title and window rule, and the scratchpad opens with it | Service.qml:486, 520 | app.launchWindow |
| S-050 | Already open outside scratchpad | With `openInSpecial` on, show moves the window into the special workspace not silently; if parked and hidden, toggles the special workspace | Service.qml:451 | app.showWindow |
| S-051 | Launch in background | With `launchForeground` off the window opens silently in the special workspace, without focus; `stowing` stays on until 300 ms after so nothing is marked read | Service.qml:493, 595 | app.launchWindow, app.stowing |
| S-052 | Launch rule fallback | If the rule missed, the window is moved once listed (poll 50 ms, up to 60 ticks), then after 200 ms the scratchpad is hidden and focus goes back to the previous window | Service.qml:547, 579 | placeTimer, backgroundFix |
| S-053 | Special name sanitized | `;`, `,` and control characters are removed from the special workspace name; empty becomes "scratchpad" | Service.qml:414 | app.specialName |
| S-054 | Follow active workspace | A parked window shown again goes to the focused normal workspace, also when the focus is in a special one | Service.qml:606 | app.moveToActive |
| S-055 | Hyprland Lua and legacy syntax | Every dispatch and rule has a Lua form and a legacy hyprlang form | Service.qml:520, 531, 667 | app.hyprDispatch |
| S-056 | Icon tag | The window gets the Hyprland tag `icon:<path to slack.svg>` on each open and raise, for docks | Service.qml:761 | app.tagWindow |
| S-057 | Window title contract | Title is "Slack" or ends in " - Slack"; it is how the app finds its own window together with the class | Service.qml:718 | app.isOurTitle |
| S-058 | On-screen detection | The window counts as on screen only when its workspace (or the special one) is shown on a monitor; GIFs and spinners stop otherwise | Service.qml:427 | app.onScreen |
| S-059 | Window made lazily | The window is built on first open and kept after close | Service.qml:812 | app.makeWindow |
| S-060 | Scratchpad first-run hint | Card shown the first time the window appears in the scratchpad with `openInSpecial` on; only on a real first run (no accounts and no settings at start) | Service.qml:630, 150 | app.scratchpadHint |
| S-061 | Scratchpad hint: Got it | Hides the card for good (`seenScratchpadHint`) | Service.qml:636 | app.dismissScratchpadHint(false) |
| S-062 | Scratchpad hint: Open as a normal window | Also turns `openInSpecial` off, moves the window to the current workspace and hides the special workspace after 250 ms | Service.qml:643, 654 | app.openAsWindow |
| S-063 | Open dialog from outside | Shows the window first, then opens the named dialog | Service.qml:707 | app.openDialog |

## Window shell and layout

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-064 | Window size | Default 1320 x 860, minimum 760 x 480; saved 1200 ms after a resize, only if visible and wider than 400 | AppWindow.qml:44, 559 | app.setSetting(windowWidth, windowHeight) |
| S-065 | Window title | "<conversation> - <workspace> - Slack"; the conversation part only in the conversation view | AppWindow.qml:35 | ws.convLabel |
| S-066 | Frame layout | Top bar 40 px, rail 72 px, then a rounded panel (radius at least 6, 1 px border at 7% text color, 6 px margin right and bottom) | AppWindow.qml:174, 187, 199 | none |
| S-067 | Rail hidden when signed out | The rail, history buttons, search box and help hide without an account; panel starts at x 8 | AppWindow.qml:195, 201 | app.signedIn |
| S-068 | Tab content | The left column shows Sidebar (home), DMs, Activity, Later or Files by rail tab | AppWindow.qml:236 | win.railTab |
| S-069 | Main content | Conversation, Threads or Drafts by `ws.view` | AppWindow.qml:306 | ws.view |
| S-070 | Files full page | Files fills the whole panel; no side pane or resize grip | AppWindow.qml:224 | win.railTab |
| S-071 | Activity full page | The Activity list fills the panel until an entry opens; then the list stays left and the message opens beside it | AppWindow.qml:223 | win.activityOpen |
| S-072 | Activity opens beside on jump | If the current conversation changes while Activity is full, it opens beside the list | AppWindow.qml:127 | ws.current |
| S-073 | Sidebar resize | Drag the 5 px edge (9 px hit area). Default 260, max 45% of the panel. Under 150 it folds to 68. Edge shows accent 50% on hover or drag. Saved on release | AppWindow.qml:257, 247 | app.setSetting(sidebarWidth) |
| S-074 | Narrow sidebar | Under 140 px the sidebar is a column of photos and icons | AppWindow.qml:239 | Sidebar.narrow |
| S-075 | Activity width | Default 42% of panel, between 340 and 640; dragged between 300 and 60%; saved as activityWidth | AppWindow.qml:227, 279 | app.setSetting(activityWidth) |
| S-076 | Side pane resize | Thread or profile pane. Default 36% between 360 and 560; dragged between 300 and (main - 320); saved as sidePaneWidth | AppWindow.qml:314, 330 | app.setSetting(sidePaneWidth) |
| S-077 | Side pane content | Profile wins over thread when both are set | AppWindow.qml:323 | ws.profileUser, ws.thread |
| S-078 | Sleep off screen | After 5 minutes off screen the conversation and side pane are released, unless a dialog, menu, picker, viewer, search, download or playing media is active; they are rebuilt when shown | AppWindow.qml:135, 141 | win.asleep |
| S-079 | Focus state | Focused only if active, visible and not being stowed; drives read marking | AppWindow.qml:171 | app.windowFocused |
| S-080 | Toast | Bottom center, 28 px margin, wraps, fade 180 ms, hides after 3800 ms; a new one replaces the text | AppWindow.qml:506 | win.toast, ws.toast |
| S-081 | Overlay order | Peek 600, search 700, scratchpad hint 780, dialogs 800, image viewer 850, menus 900, toast and downloads 950 | AppWindow.qml:364-540 | none |
| S-082 | Delete message confirmation | Title "Delete message", text, preview of the message, red "Delete"; Enter deletes, Esc cancels | AppWindow.qml:69 | ws.deleteMessage |
| S-083 | Scratchpad hint card | Under the top bar, max 500 px, info icon, two buttons ("Open as a normal window", primary "Got it"), fade 180 ms | AppWindow.qml:445 | app.dismissScratchpadHint |
| S-084 | Dialog focus return | When a dialog or menu closes, the keyboard goes back to the item that had it before the first one opened | DialogHost.qml:18, MenuLayer.qml:27 | win.dialog |

## Rail

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-085 | Stacked workspaces (default) | Only the current workspace tile (36 px); with more than one, a narrower layer peeks 5 px below, lighter on hover | Rail.qml:51, 66 | app.workspaces |
| S-086 | Expanded workspaces | All workspaces as tiles with 14 px spacing, and a divider below them | Rail.qml:51, 137 | setting railWorkspaces |
| S-087 | Current workspace ring | Expanded only: 2 px ring, 4 px gap, bright for the current, 30% on hover for others | Rail.qml:79 | none |
| S-088 | Workspace badge | Red count: stacked shows the total of the other workspaces; expanded shows each other workspace's own total | Rail.qml:59, 97 | ws.attention.total |
| S-089 | Workspace dot | A bright dot when there is no count but there are unread channels | Rail.qml:60, 104 | ws.attention.channels |
| S-090 | Workspace icon | Team picture, or initials on a color from the team id; 200 ms wait before initials, 120 ms fade over them | WorkspaceIcon.qml:24, 51 | app.photoFile |
| S-091 | Click workspace tile: stacked | Opens the workspace switcher card beside it | Rail.qml:122, 332 | dialog workspaces |
| S-092 | Click workspace tile: expanded | Switches to it; on the current one opens the workspace menu | Rail.qml:123 | app.switchTo |
| S-093 | Right-click workspace tile | Opens the workspace menu | Rail.qml:121 | none |
| S-094 | Workspace tooltip | Stacked: name, plus "Switch workspace" with more than one. Expanded: name plus "Ctrl+N" for the first nine | Rail.qml:127 | none |
| S-095 | Workspace menu header | Name and `<domain>.slack.com` | Rail.qml:362 | ws.team |
| S-096 | Workspace menu: other workspaces | One item per other workspace with a Ctrl+N hint | Rail.qml:363 | app.switchTo |
| S-097 | Workspace menu: Add a workspace | Opens the add dialog | Rail.qml:368 | dialog addWorkspace |
| S-098 | Workspace menu: Invite people to <name> | Opens the invite dialog | Rail.qml:369 | dialog invite |
| S-099 | Workspace menu: Preferences | Opens Preferences | Rail.qml:370 | dialog preferences |
| S-100 | Workspace menu: Customize workspace | Opens Slack's emoji page in the browser; disabled without a domain | Rail.qml:371 | openUrlExternally |
| S-101 | Workspace menu: Sign out of <name> | Red; asks for confirmation | Rail.qml:374 | app.signOut |
| S-102 | Home tab | Opens the sidebar; badge counts channel mentions | Rail.qml:143 | ws.attention.mentions |
| S-103 | Home dot | Unread channels without mentions: red dot on Home, quiet dot from other tabs | Rail.qml:146 | ws.attention.channels |
| S-104 | DMs tab | Toggles DMs and Home; badge counts conversations waiting | Rail.qml:152 | ws.attention.dmConvs |
| S-105 | Activity tab | Toggles; with a message open beside the list it first goes back to the full list. Badge counts unread entries | Rail.qml:159 | ws.activityUnread() |
| S-106 | Files tab | Toggles Files and Home; no badge | Rail.qml:170 | win.railTab |
| S-107 | Later tab | Toggles Later and Home; no badge | Rail.qml:176 | win.railTab |
| S-108 | More menu: Threads | Goes Home and shows Threads; hint Ctrl+Shift+T | Rail.qml:187 | ws.showView("threads") |
| S-109 | More menu: Drafts & sent | Goes Home and shows Drafts | Rail.qml:188 | ws.showView("drafts") |
| S-110 | More menu: Browse channels | Opens the dialog; hint Ctrl+Shift+L | Rail.qml:189 | dialog browse |
| S-111 | More menu: People | Opens the people directory | Rail.qml:190 | dialog people |
| S-112 | More menu: Invite people | Opens the invite dialog | Rail.qml:192 | dialog invite |
| S-113 | Rail tab look | 36 px rounded square with label below (bold, tiny). Active 22% fill, hover 13% fill; icon scales to 1.08 in 120 ms on hover when not active | RailTab.qml:22 | none |
| S-114 | Create button (+) | Round 36 px button; menu "Create" | Rail.qml:204 | none |
| S-115 | Create menu: Message | Opens New message; hint Ctrl+N | Rail.qml:216 | dialog newMessage |
| S-116 | Create menu: Channel | Opens New channel | Rail.qml:217 | dialog newChannel |
| S-117 | Create menu: Invite people | Opens Invite | Rail.qml:219 | dialog invite |
| S-118 | Create menu: Add a workspace | Opens Add a workspace | Rail.qml:220 | dialog addWorkspace |
| S-119 | Pause button (moon) | Round button; filled bright while paused. Tooltip "Pause notifications" or "Notifications paused until <time>" | Rail.qml:226 | ws.dnd |
| S-120 | Update button | Green pill over the photo "↑ <version>"; "updating…" gray while it runs; "↻ reload" when updated but not loaded. Tooltip explains the restart | Rail.qml:251 | app.updater.update() |
| S-121 | Your photo | 36 px avatar with presence dot; click opens the account card | Rail.qml:295 | dialog account |
| S-122 | Your status on the rail | Status emoji in a 22 px circle over the photo's top edge; speech balloon if the status has only text. Hover shows text and expiry; click opens the status dialog | Rail.qml:304 | ws.statusOf, dialog status |
| S-123 | Workspace switcher card | 320 px card beside the rail: icon, name, domain, unread badge or dot, Ctrl+N, check on the current; scrolls when long | DlgWorkspaces.qml:73, 118 | app.switchTo |
| S-124 | Workspace switcher keys | Up, Down, Tab wrap; Enter or Space picks; digits 1 to 9 pick; Esc or a click outside closes | DlgWorkspaces.qml:53 | app.switchTo |
| S-125 | Workspace switcher: Add a workspace | Last row | DlgWorkspaces.qml:219 | dialog addWorkspace |

## Rail cards

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-126 | Hover card | Hovering DMs, Activity, Files or Later opens a 340 x max 540 card beside the rail after 200 ms | AppWindow.qml:83, 361 | win.peekHover |
| S-127 | Hover card switch | With a card open, moving to another tab changes it at once | AppWindow.qml:96 | win.peekHover |
| S-128 | Hover card close | Hides 250 ms after the mouse leaves both the tab and the card, or when the tab changes | AppWindow.qml:110, 25 | win.closePeek |
| S-129 | Hover card blocked | Not shown for the tab you are on, nor over a menu or dialog | AppWindow.qml:92 | win.peekHover |
| S-130 | Unreads switch in cards | Small switch labeled "Unreads", 120 ms knob move | UnreadsSwitch.qml:6 | none |

## Sidebar

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-131 | Header workspace button | Name in bold 18 px with caret, elided, hover fill; opens the workspace menu | Sidebar.qml:38 | none |
| S-132 | Compose button | Tooltip "New message  Ctrl+N"; centered when narrow | Sidebar.qml:78 | dialog newMessage |
| S-133 | Updates stop off screen | The list does not follow events while the window is not visible and catches up when shown | Sidebar.qml:23 | ws.sidebarRows |
| S-134 | Row heights | Section 32 (14 narrow) plus a 10 px gap before all but the first; other rows 28 (40 narrow) | SidebarRow.qml:43 | none |
| S-135 | Threads and Drafts rows | Navigation rows with icon; bold when unread; Threads shows a red mention badge; Drafts shows a gray count | SidebarRow.qml:187, 324, 329 | ws.showView |
| S-136 | Slackbot link row | A navigation row with a user opens that DM and shows its photo | SidebarRow.qml:210, 400 | ws.openDm |
| S-137 | Selected row | Neutral 15% veil with bright bold text | SidebarRow.qml:36 | row.active |
| S-138 | Hover and press on rows | 5.5% and 10% text color fill | SidebarRow.qml:37 | none |
| S-139 | Unread row | Bold bright text; while the window is focused the open conversation reads as read | SidebarRow.qml:24 | ws.focused |
| S-140 | Unread bar | 3 px bar at the left edge for unread rows, if the preference is on (default on); not on the selected row or narrow | SidebarRow.qml:47 | app.unreadBar |
| S-141 | Unread background | Blue 10% fill on unread rows, if the preference is on (default off) | SidebarRow.qml:38 | app.unreadBackground |
| S-142 | Muted row | Text at 45%, bell-off icon at the right unless it has mentions | SidebarRow.qml:27, 316 | row.muted |
| S-143 | Mention badge | Red count at the right; "99+" above 99 | SidebarRow.qml:324, Badge.qml:10 | row.mentions |
| S-144 | Draft icon | Pencil at the right when the conversation has a draft | SidebarRow.qml:309 | row.draft |
| S-145 | Channel icon | "#" for public, lock for private, globe for external shared | SidebarRow.qml:187 | row.convKind, row.ext |
| S-146 | DM leading | Photo with presence, or only a presence dot when Slack's setting hides photos | SidebarRow.qml:198, 208 | ws.sidebarAvatars |
| S-147 | Group DM leading | Square with the number of members (at least 2) | SidebarRow.qml:224 | row.members |
| S-148 | Typing in the sidebar | The leading icon is replaced by three animated dots; tooltip lists who types when narrow or truncated | SidebarRow.qml:239, 393 | ws.typingIn |
| S-149 | DM status emoji | After the name, with status tooltip | SidebarRow.qml:285 | ws.statusOf |
| S-150 | Own DM | Name followed by a dim "you" | SidebarRow.qml:276 | row.self |
| S-151 | Add rows | "Add channels" opens Browse channels; "Add coworkers" or "Invite people" opens Invite | SidebarRow.qml:267, 402 | dialog browse, invite |
| S-152 | Row tooltip | Only when narrow or when the name is cut | SidebarRow.qml:393 | none |
| S-153 | Narrow badges | Badge or 8 px dot over the icon; sections become a line | SidebarRow.qml:92, 339 | none |
| S-154 | Open conversation | Left click | SidebarRow.qml:403 | ws.open |
| S-155 | Middle click marks as read | On a conversation row | SidebarRow.qml:388 | ws.markRead |
| S-156 | Section icon and caret | Shows the section's emoji or a star for Starred; on header hover it becomes the caret; click on it folds the section | SidebarRow.qml:99 | ws.toggleCollapsed |
| S-157 | Section click | Click anywhere on the header folds or expands it; collapsed state is saved | SidebarRow.qml:399 | ws.toggleCollapsed |
| S-158 | Section hover buttons | "Section options" (⋮); "+" on Channels ("Add channels") and Direct messages ("New message") | SidebarRow.qml:154 | sidebar.sectionMenu |
| S-159 | Drag conversation | Starts after 8 px; a pill with the name follows; the target section has a 12% accent fill and a 2 px line; drop moves it | SidebarRow.qml:370, Sidebar.qml:126, 170 | ws.dropConversation |
| S-160 | Drag rules | Only DMs may go to Direct messages, no DMs into Channels, no drop in the same section; not while narrow | Sidebar.qml:140 | sidebar.dropSection |
| S-161 | Drag section | A header dropped on another section moves before it; not for Silenced | Sidebar.qml:167 | ws.moveSectionBefore |
| S-162 | Drag autoscroll | Within 30 px of an edge the list scrolls 12 px per move | Sidebar.qml:155 | none |
| S-163 | Unread pills | "↑/↓ Unread mentions" (red) or "More unreads" (neutral) when such rows are out of view; click glides to the row | Sidebar.qml:195, 223, 234 | sidebar.reveal |
| S-164 | Sidebar wheel | Smooth wheel 118 px per notch, touchpad x1.8 | Sidebar.qml:121 | none |
| S-165 | Section order and titles | Slack's own order: Starred, own sections, user groups (if not hidden), Slack Connect, Channels, Direct messages, Apps; Silenced always last. Without sections from Slack: Starred, Direct messages, Channels | lib/Model.js:565, 643 | Model.sidebar |
| S-166 | Silenced section | All muted channels gather in "Silenced", sorted by name, collapsed by default | lib/Model.js:586, 665, 670 | Model.sidebar |
| S-167 | Direct message order | Unread first by newest, then by name; only open, unread or current ones; without Slack's open list, the 15 newest | lib/Model.js:599 | Model.sidebar |
| S-168 | Apps section | Bot DMs and Slack notices; Slackbot first, then by name | lib/Model.js:590, 615 | Model.sidebar |
| S-169 | Own DM in Starred | Your own DM is first in Starred, the rest by name | lib/Model.js:619 | Model.sidebar |
| S-170 | Hidden conversations | Archived, not joined, deactivated people, and the USEARCH and UCHANNELEXPERT bots do not show | lib/Model.js:526 | Model.sidebar |
| S-171 | Section filter rules | Unread, mentioned, open or with a draft always stays; "Active only" hides conversations dormant for 30 days unless opened lately | lib/Model.js:545 | Model.sidebar |
| S-172 | Collapsed section content | A collapsed section still shows the current conversation, mentions and unread rows (Silenced: only current and mentions); its header is bold if something is unread | lib/Model.js:680, 688 | Model.pushSection |
| S-173 | Add row conditions | Only when the section shows all; for DMs also needs more than 10 of them or the right to invite | lib/Model.js:697 | Model.pushSection |

## Sidebar menus

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-174 | Workspace menu: Invite people to <name> | Opens Invite | Sidebar.qml:252 | dialog invite |
| S-175 | Workspace menu: Set a status | Hint Ctrl+Shift+Y | Sidebar.qml:254 | dialog status |
| S-176 | Workspace menu: Set yourself as away / active | Toggles presence | Sidebar.qml:255 | ws.setAway |
| S-177 | Workspace menu: Pause notifications | Submenu: 30 minutes, 1 hour, 2 hours, until tomorrow, until next week, Custom… | Sidebar.qml:256, 276 | ws.pause, dialog pause |
| S-178 | Workspace menu: Resume notifications | Replaces Pause while paused | Sidebar.qml:256 | ws.resume |
| S-179 | Workspace menu: Profile | Opens your profile in the side pane | Sidebar.qml:259 | ws.profileUser |
| S-180 | Workspace menu: Preferences | Hint "Ctrl+," | Sidebar.qml:260 | dialog preferences |
| S-181 | Workspace menu: Customize workspace | Browser; disabled without a domain | Sidebar.qml:262 | openUrlExternally |
| S-182 | Workspace menu: Browse channels | Opens the dialog | Sidebar.qml:264 | dialog browse |
| S-183 | Workspace menu: Create a section | Opens the dialog | Sidebar.qml:265 | dialog newSection |
| S-184 | Workspace menu: Mark all as read | Hint Shift+Esc | Sidebar.qml:266 | ws.markAllRead |
| S-185 | Workspace menu: Reload | Hint Ctrl+R | Sidebar.qml:267 | ws.start, ws.loadDirectory(true) |
| S-186 | Workspace menu: Sign out | Red, with confirmation | Sidebar.qml:269 | app.signOut |
| S-187 | Conversation menu: Mark as read | Disabled when nothing is unread | Sidebar.qml:295 | ws.markRead |
| S-188 | Conversation menu: Star conversation / Remove from starred | Depends on the current state | Sidebar.qml:296 | ws.setStar |
| S-189 | Conversation menu: Move conversation | Submenu with Starred, Channels, Direct messages and own sections | Sidebar.qml:300 | ws.setStar, ws.moveToSection |
| S-190 | Conversation menu: Notifications: All new messages | Channels only; check mark on the current level | Sidebar.qml:311 | ws.setNotify(all) |
| S-191 | Conversation menu: Notifications: Mentions | Channels only | Sidebar.qml:312 | ws.setNotify(mentions) |
| S-192 | Conversation menu: Notifications: Mute | Channels only | Sidebar.qml:313 | ws.setNotify(mute) |
| S-193 | Conversation menu: View profile | DM: opens the profile pane; group DM: opens details | Sidebar.qml:317 | ws.profileUser |
| S-194 | Conversation menu: View channel details | Channels | Sidebar.qml:318 | dialog details |
| S-195 | Conversation menu: Copy name | Toast "Copied" | Sidebar.qml:319 | app.copy |
| S-196 | Conversation menu: Copy link | Toast "Link copied" | Sidebar.qml:320 | U.convUrl |
| S-197 | Conversation menu: Open in browser | Opens the conversation in Slack's web app | Sidebar.qml:321 | app.openInBrowser |
| S-198 | Conversation menu: Close conversation | DMs and group DMs only | Sidebar.qml:324 | ws.closeDm |
| S-199 | Conversation menu: Leave channel | Red; channels only, not the general channel; no confirmation | Sidebar.qml:327 | ws.leave |
| S-200 | Section menu: Create a channel | Own sections (created in that section) and Channels | Sidebar.qml:339, 341 | dialog newChannel |
| S-201 | Section menu: Browse channels | Channels section only | Sidebar.qml:342 | dialog browse |
| S-202 | Section menu: New message | Direct messages section only | Sidebar.qml:345 | dialog newMessage |
| S-203 | Section menu: Rename | Own sections only, under "Manage section" | Sidebar.qml:348 | dialog renameSection |
| S-204 | Section menu: Create a new section | Always | Sidebar.qml:349 | dialog newSection |
| S-205 | Section menu: Move section up | Not for Silenced; disabled at the top | Sidebar.qml:352 | ws.moveSection(-1) |
| S-206 | Section menu: Move section down | Not for Silenced; disabled at the bottom | Sidebar.qml:353 | ws.moveSection(1) |
| S-207 | Section menu: Expand / Collapse | Depends on state | Sidebar.qml:355 | ws.toggleCollapsed |
| S-208 | Section filter: Active only | Paid teams only, not for the priority section. Description "New activity within the last 30 days" | Sidebar.qml:357 | ws.setSectionFilter(active) |
| S-209 | Section filter: Unreads | Same conditions | Sidebar.qml:359 | ws.setSectionFilter(hid) |
| S-210 | Section filter: Mentions | Same conditions, not for Direct messages | Sidebar.qml:361 | ws.setSectionFilter(mentions) |
| S-211 | Section filter: All | Same conditions | Sidebar.qml:361 | ws.setSectionFilter(all) |
| S-212 | Section menu: Delete section… | Red; own sections; confirmation says its conversations go back to Channels and Direct messages | Sidebar.qml:371 | ws.deleteSection |

## Top bar and history

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-213 | Back button | Disabled (40% opacity) with an empty stack; tooltip "Back  Alt+←" | TopBar.qml:20 | ws.goBack |
| S-214 | Forward button | Disabled with an empty stack; tooltip "Forward  Alt+→" | TopBar.qml:28 | ws.goForward |
| S-215 | History menu | "Recent": up to 12 distinct conversations from the back stack, newest first, with lock, person or channel icon; "Nothing here yet" when empty | TopBar.qml:36 | ws.backStack, ws.open |
| S-216 | Search box | Centered, 48% of width up to 720 px, "Search <workspace>"; click opens search | TopBar.qml:60 | win.search |
| S-217 | Help menu: Keyboard shortcuts | Hint Ctrl+/ | TopBar.qml:114 | dialog shortcuts |
| S-218 | Help menu: Preferences | Hint "Ctrl+," | TopBar.qml:115 | dialog preferences |
| S-219 | Help menu: About this app | Opens About | TopBar.qml:117 | dialog about |

## Conversation

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-220 | Header name button | Photo with presence (DM) or icon (lock, people, archive, #), bold 18 px name up to 45% of width, DM status emoji, caret; click opens the profile (DM) or details | ConversationView.qml:51, 323 | dialog details, ws.profileUser |
| S-221 | Members button | Count with people icon, only for channels; tooltip "View all members of this channel"; opens details on Members | ConversationView.qml:126 | dialog details(members) |
| S-222 | Star button | Yellow filled star when starred; hidden when read-only | ConversationView.qml:144 | ws.setStar |
| S-223 | Search in conversation button | Opens search with `in:#channel ` or `in:@handle ` | ConversationView.qml:152, 26 | win.search |
| S-224 | Ctrl+F | Same as the search button | ConversationView.qml:29 | win.search |
| S-225 | Header menu: View full profile / Open channel details | Hint Ctrl+Shift+I | ConversationView.qml:333 | cv.details |
| S-226 | Header menu: Notifications: All new messages | Channels only, check mark on current level | ConversationView.qml:337 | ws.setNotify(all) |
| S-227 | Header menu: Notifications: Mentions | Channels only | ConversationView.qml:338 | ws.setNotify(mentions) |
| S-228 | Header menu: Notifications: Mute | Channels only | ConversationView.qml:339 | ws.setNotify(mute) |
| S-229 | Header menu: Mark as read | Always | ConversationView.qml:342 | ws.markRead |
| S-230 | Header menu: Copy link | Toast "Link copied" | ConversationView.qml:344 | app.copy |
| S-231 | Header menu: Open in browser | Slack web page of the conversation | ConversationView.qml:345 | app.openInBrowser |
| S-232 | Header menu: Leave channel | Red; not for DMs nor the general channel | ConversationView.qml:348 | ws.leave |
| S-233 | Header menu: Close conversation | DMs and group DMs only | ConversationView.qml:352 | ws.closeDm |
| S-234 | Messages tab | Default tab; restored on each conversation change | ConversationView.qml:178, 23 | none |
| S-235 | Pins tab | "Pins N"; visible only with pins (or while open) | ConversationView.qml:179 | ws.pinsOf |
| S-236 | Add tab (+): Edit topic | Disabled in DMs; opens details, About, editing the topic | ConversationView.qml:191 | dialog details(edit topic) |
| S-237 | Add tab (+): Add people | Disabled in DMs; opens details, Members, add mode | ConversationView.qml:192 | dialog details(add) |
| S-238 | Topic in tab bar | One line, right side, max 45%, markup removed; click opens About | ConversationView.qml:196 | dialog details(about) |
| S-239 | Pins list | Cards with "Pinned by <name>" or "Pinned by you" and the full message; double-click jumps to it (or to its thread parent) | PinsList.qml:17, 55 | ws.pinsOf, ws.open(ts) |
| S-240 | Pins empty state | "Nothing is pinned here yet." | PinsList.qml:63 | none |
| S-241 | Paused notice | "<name> has paused their notifications." italic above the composer in a DM | ConversationView.qml:254 | ws.isPaused |
| S-242 | Typing line | Under the composer: dots and "A is typing", "A and B are typing", "Several people are typing" | ConversationView.qml:287, lib/Model.js:767 | ws.typingIn |
| S-243 | Typing dots | Three dots, wave step every 220 ms, stops off screen | TypingDots.qml:13 | app.onScreen |
| S-244 | No conversation | "Pick a conversation", or "Loading your workspace…" before boot | ConversationView.qml:309 | ws.booted |
| S-245 | Composer focus on open | The message box takes the focus on each conversation change | ConversationView.qml:23 | cv.focusComposer |
| S-246 | Read-only: archived channel | "You're viewing an archived channel" with "Unarchive channel" | ReadOnlyNotice.qml:42, 86 | ws.setArchived(false) |
| S-247 | Read-only: channel preview | "You're viewing #name" with primary "Join channel" | ReadOnlyNotice.qml:43, 79 | ws.join |
| S-248 | Read-only: deactivated account | "You are viewing the archives of a deactivated account" with "Close", which goes back and closes the DM | ReadOnlyNotice.qml:23, 47 | ws.goBack, ws.closeDm |
| S-249 | Intro: DM | 72 px photo, name, title, text "This conversation is just between @X and you…" and "View profile" | ConversationIntro.qml:26, 91 | ws.profileUser |
| S-250 | Intro: own DM | "This is your space. Draft messages, list your to-dos…"; no profile button | ConversationIntro.qml:92 | none |
| S-251 | Intro: group DM | "This is the very beginning of your direct message history with …" with names in bold | ConversationIntro.qml:97 | Model.mpimMembers |
| S-252 | Intro: channel | Big name; "@X created this channel on <date>. This is the very beginning of the #name channel." and the description | ConversationIntro.qml:101 | none |
| S-253 | Intro: Add people | Channels you are in, not archived | ConversationIntro.qml:60 | dialog details(add) |
| S-254 | Intro: Add description | Only when the channel has no description | ConversationIntro.qml:68 | dialog details(edit purpose) |
| S-255 | Toast: no access | "You don't have access to this conversation" | core/Workspace.qml:1777 | ws.open |
| S-256 | Toast: mark all read | "N conversations marked as read" | core/Workspace.qml:2148 | ws.markAllRead |
| S-257 | Toast: join | "You joined #x" | core/Workspace.qml:3152 | ws.join |
| S-258 | Toast: unarchive | "#x unarchived" | core/Workspace.qml:3185 | ws.setArchived |

## Message list

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-259 | Opens at New line | With unread messages the first new one is at the top; held for 3000 ms while images load, until the user scrolls | MessageList.qml:42, 253 | ws.newLines |
| S-260 | Opens at newest | Without unread it opens at the bottom and stays there while content grows | MessageList.qml:52, 158 | none |
| S-261 | Stick to newest | New messages keep the view at the bottom only when within 8 px of it; never while the user scrolls | MessageList.qml:41, 163 | none |
| S-262 | Load older | Older pages load when the view is in the top 8%; row "Loading messages…" with dots | MessageList.qml:186, 147 | ws.loadOlder |
| S-263 | Jump to recent messages | Blue pill at the bottom when more than 120 px up or in an old stretch; glides down, or loads the newest page and glides in | MessageList.qml:204, 213, 401 | ws.jumpToPresent |
| S-264 | Jump to a message | Centers it; glides if the conversation was already open, instant otherwise; the message flashes | MessageList.qml:237, 391 | ws.jumpTo |
| S-265 | Message wheel | Smooth wheel 145 px per notch, touchpad x1.8 | MessageList.qml:169 | none |
| S-266 | Messages sit at the bottom | A conversation hangs from the message box; a short thread hangs from the top | MessageList.qml:86 | none |
| S-267 | Keyboard selection start | Up in the empty message box selects the newest message | MessageList.qml:302 | list.selectLatest |
| S-268 | Keyboard selection move | Up goes older, Down newer; Down past the newest and Esc go back to the box; Up past the oldest loads more, or selects the thread parent | MessageList.qml:336, 375 | list.step |
| S-269 | Selection ring | 2 px accent ring with a 3 px 30% glow; row kept in view with 24 px above for the toolbar | MessageItem.qml:184, MessageList.qml:319 | none |
| S-270 | Selection against mouse | While the keyboard leads, only the selected row lights up; a real mouse move gives hover back | MessageList.qml:191 | none |
| S-271 | Selection after delete | The newer neighbor takes the selection, else the older, else the box | MessageList.qml:350 | list.keepSel |
| S-272 | Selection held under overlays | Stays lit while a menu, picker or dialog is open | MessageList.qml:280, 369 | none |

## Message item

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-273 | Grouping | Same author within 300 s goes under one header; a new day, the New line, a pin, a tombstone or a thread broadcast starts a new header | lib/Model.js:436 | Model.messageRows |
| S-274 | Day divider | Line with centered pill with the day label | MessageItem.qml:69 | U.dayLabel |
| S-275 | New line | Red line with a "New" tag at the right; not in threads | MessageItem.qml:97 | ws.newLines |
| S-276 | Joins and leaves | A run on the same day folds in one dim line ("A and 3 others joined #x. Also, B left."), time after it; names open profiles; icon plus, or minus when all left; one with reactions stands alone | MessageItem.qml:119, lib/Model.js:416, 464 | Model.membershipSentence |
| S-277 | Join line hover | Lights up with a toolbar and can be reacted to | MessageItem.qml:127 | none |
| S-278 | Row hover | 5.5% fill, 260 ms color transition | MessageItem.qml:179 | none |
| S-279 | Mention highlight | 7% yellow row and a 3 px yellow bar when a message mentions you (not your own) | MessageItem.qml:50, 182 | Mrkdwn.mentionsMe |
| S-280 | Jump flash | Yellow 16% fill that fades with the 260 ms transition | MessageItem.qml:51 | ws.flashTs |
| S-281 | Edit highlight | Yellow 6% fill while a message is edited | MessageItem.qml:179 | ws.editing |
| S-282 | Photo | 36 px; click opens the profile | MessageItem.qml:268 | ws.profileUser |
| S-283 | App with emoji face | An app that posts with icon_emoji shows that emoji as photo | MessageItem.qml:282 | ws.author |
| S-284 | Author name | Bold; underlined on hover; click opens the person's or app's profile | MessageItem.qml:330, 545 | ws.profileUser, ws.profileHint |
| S-285 | Author status emoji | 16 px after the name with status tooltip | MessageItem.qml:348 | ws.statusOf |
| S-286 | APP tag | Small gray tag for apps; click opens the app profile | MessageItem.qml:368 | ws.author |
| S-287 | Time | After the name; tooltip with full day and time; click opens the message permalink | MessageItem.qml:381 | ws.permalink |
| S-288 | Grouped message time | Shown in the photo column on hover, without AM or PM | MessageItem.qml:305 | U.tsTime |
| S-289 | Pending message | Body at 60% opacity, clock icon, no toolbar and no menu | MessageItem.qml:403, 451 | msg.pending |
| S-290 | Edited mark | "(edited)" small and dim after the last line of text, or below a non-text body | MessageItem.qml:443, 453 | msg.edited |
| S-291 | Pinned label | "Pinned by you" or "Pinned by <name>" with yellow pin above the message | MessageItem.qml:225, 556 | ws.pinsOf |
| S-292 | Thread broadcast label | "replied to a thread" italic; click opens the thread; not inside a thread | MessageItem.qml:235 | ws.openThread |
| S-293 | Ephemeral label | Eye icon and "Only visible to you"; body dim | MessageItem.qml:251 | msg.ephemeral |
| S-294 | Tombstone | Trash can in the photo place and "This message was deleted."; keeps reactions and replies | MessageItem.qml:293, 413 | msg.tombstone |
| S-295 | Compact spacing | Row padding 2 instead of 4, header top 4 instead of 8 | MessageItem.qml:57, 170 | app.compact |
| S-296 | Edit in place | The composer replaces the body, prefilled; Save, Cancel | MessageItem.qml:463 | ws.editing |
| S-297 | Thread summary | Up to 5 photos of 24 px, "N replies" (link color), "Last reply <when>"; on hover a border, "View thread" and an arrow; click opens the thread | ThreadSummary.qml:7 | ws.openThread |
| S-298 | System messages | Topic, description, rename, join, leave, archive, unarchive, made private, made public and pinned messages have localized dim text | lib/Mrkdwn.js:789 | Mrkdwn.systemText |
| S-299 | Huddle message | "started a huddle" as dim text; no join | lib/Mrkdwn.js:832 | none |

## Message toolbar and menu

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-300 | Toolbar | Appears over the top right of the hovered or selected row, 34 px high, 16 px from the right; one shared per list; hidden while a menu is open, while editing or pending; hovering it keeps the row lit | MessageToolbar.qml:8, MessageItem.qml:44 | none |
| S-301 | Toolbar: quick reactions | Your one-click reactions as emoji buttons, then a divider | MessageToolbar.qml:39 | ws.quickReactions, ws.react, ws.bumpEmoji |
| S-302 | Toolbar: Add reaction | Opens the emoji picker | MessageToolbar.qml:51 | win.emojiPicker, ws.react |
| S-303 | Toolbar: Reply in thread | Not in a thread, tombstone or join line | MessageToolbar.qml:53 | ws.openThread |
| S-304 | Toolbar: Forward message | Not for tombstone or join line | MessageToolbar.qml:54 | dialog forward |
| S-305 | Toolbar: Save for later | Toggles; red filled bookmark when saved, tooltip "Remove from Later" | MessageToolbar.qml:55 | ws.toggleSaved |
| S-306 | Toolbar: More actions | Opens the message menu | MessageToolbar.qml:64 | item.openMenu |
| S-307 | Right-click message | Opens the same menu at the pointer | MessageItem.qml:213 | item.openMenu |
| S-308 | Menu: reactions row | Five emoji: one-click ones, then most used, with your skin tone | MessageItem.qml:640 | ws.frequentEmoji, ws.react |
| S-309 | Menu: Add reaction… | Hint R | MessageItem.qml:646 | win.emojiPicker |
| S-310 | Menu: Reply in thread | Hint T; not in a thread | MessageItem.qml:657 | ws.openThread |
| S-311 | Menu: Forward message… | Hint F | MessageItem.qml:658 | dialog forward |
| S-312 | Menu: Save for later / Remove from Later | Hint A | MessageItem.qml:659 | ws.toggleSaved |
| S-313 | Menu: Edit message | Hint E; own messages only | MessageItem.qml:662 | ws.editing |
| S-314 | Menu: Mark unread | Hint U; not for replies in a thread | MessageItem.qml:665 | ws.markUnread |
| S-315 | Menu: Remind me: In 20 minutes | Submenu item | MessageItem.qml:581 | ws.remind(20) |
| S-316 | Menu: Remind me: In 1 hour | Submenu item | MessageItem.qml:582 | ws.remind(60) |
| S-317 | Menu: Remind me: In 3 hours | Submenu item | MessageItem.qml:583 | ws.remind(180) |
| S-318 | Menu: Remind me: Tomorrow | 9:00 tomorrow | MessageItem.qml:584 | ws.remind, U.minutesUntilTomorrow9 |
| S-319 | Menu: Remind me: Next week | Monday 9:00 | MessageItem.qml:585 | ws.remind, U.minutesUntilNextWeek9 |
| S-320 | Menu: Get notified about new replies / Turn off notifications for replies | Only when the message is in or heads a thread (always on a tombstone) | MessageItem.qml:592, 667 | ws.setFollow |
| S-321 | Menu: Pin to conversation / Unpin from conversation | Hint P | MessageItem.qml:669 | ws.togglePin |
| S-322 | Menu: Copy link | Hint L; toast "Link copied" | MessageItem.qml:670 | ws.permalink |
| S-323 | Menu: Copy message | Plain text; toast "Message copied" | MessageItem.qml:671 | Mrkdwn.flat |
| S-324 | Menu: Delete message… | Red, hint Del; own messages only; confirmation | MessageItem.qml:674 | win.confirmDelete, ws.deleteMessage |
| S-325 | Reduced menu: tombstone | Reactions, reply notifications and Copy link only | MessageItem.qml:649 | none |
| S-326 | Reduced menu: join line | Reactions, Mark unread and Copy link only | MessageItem.qml:652 | none |
| S-327 | Toast: Marked unread | After Mark unread | core/Workspace.qml:2157 | ws.markUnread |
| S-328 | Toast: Later | "Saved for later" or "Removed from Later" | core/Workspace.qml:3039 | ws.toggleSaved |
| S-329 | Toast: Reminder created | After a reminder | core/Workspace.qml:3051 | ws.remind |
| S-330 | Toast: reply notifications | "You'll be notified about replies" or "Reply notifications off" | core/Workspace.qml:3059 | ws.setFollow |
| S-331 | Toast: Forwarded | "Forwarded to <place>" | core/Workspace.qml:3079 | ws.forward |

## Reactions

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-332 | Reaction pill | Emoji 16 px and count, 26 px high; yours in blue with border and bold count; click toggles yours | Reactions.qml:19 | ws.react |
| S-333 | Reaction tooltip | Emoji 60 px on a light square and "You, Ana and 3 others reacted with :name:" with names in bold | ReactionTip.qml:8 | Model.people |
| S-334 | Add reaction pill | Last pill with a smile icon, tooltip "Add reaction" | Reactions.qml:61 | win.emojiPicker |

## Rich text and message body

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-335 | Text styles | Bold, italic, underline, strike and inline code (code color on a tint, monospace, exact spaces) | lib/Mrkdwn.js:111, 283 | Mrkdwn.richInline |
| S-336 | User mention pill | "@name" on a blue tint, yellow for you; click opens the profile; unknown names are looked up | lib/Mrkdwn.js:54, MessageBody.qml:36 | ws.profileUser |
| S-337 | Channel mention pill | "#name" or lock; click opens the channel | lib/Mrkdwn.js:64 | ws.open |
| S-338 | Broadcast pill | @here, @channel and @everyone in yellow | lib/Mrkdwn.js:73 | none |
| S-339 | User group pill | Blue pill, not clickable | lib/Mrkdwn.js:146, 313 | none |
| S-340 | Links | Link color, no underline, label formatting kept; http, https and mailto open outside; Slack links open in the app | lib/Mrkdwn.js:135 | app.openUrl |
| S-341 | App link pill | attachment_mention: icon and title on the link tint | lib/Mrkdwn.js:307 | app.openUrl |
| S-342 | Date tokens | Slack date formats, with Today, Yesterday and Tomorrow where asked, in the app's language and clock | lib/Mrkdwn.js:169 | Mrkdwn.dateFormat |
| S-343 | Color value | Hex color followed by a swatch | lib/Mrkdwn.js:327 | none |
| S-344 | Emoji in text | Slack pictures 18 px, or the system font by preference; custom ones as images; unknown stay `:name:` | lib/Mrkdwn.js:80 | Emoji.resolve |
| S-345 | Jumbo emoji | A message with only emoji and no files draws them 1.9 times larger | lib/Mrkdwn.js:839 | Emoji.onlyEmoji |
| S-346 | Animated emoji in text | GIFs play over the text only while in view and the window is on screen | RichText.qml:130, 228 | Mrkdwn.animated |
| S-347 | Emoji tooltip | Hover: bubble with the emoji 60 px on a light 80 px square and its `:name:` | EmojiTip.qml:7, RichText.qml:177 | none |
| S-348 | Click emoji copies | Standard as character, custom as `:name:`; toast "Copied …" | RichText.qml:203 | app.copy, ws.say |
| S-349 | Select text | Mouse selection, Shift+arrows extend it, Ctrl+A, accent 35% selection; I-beam over text and hand over links | RichText.qml:38, 159 | none |
| S-350 | Copy selection | Ctrl+C gives plain text with emoji as characters or `:name:` | RichText.qml:102 | app.copy |
| S-351 | Typing from a selection | A typed character, Backspace, Enter or Esc sends the keyboard back to the composer without losing the key | RichText.qml:56, 91 | focusComposer |
| S-352 | Lists | Bullets by depth (three marks), numbers 1, a, i by depth, start offset, up to 8 levels | lib/Mrkdwn.js:344, 373 | none |
| S-353 | Quote | 4 px bar at 28% and 14 px indent | MessageBody.qml:89 | none |
| S-354 | Code block | Monospace box with border, wraps anywhere, tabs as 4 spaces, selectable; Copy button on hover, toast "Code copied" | MessageBody.qml:105 | app.copy |
| S-355 | Me message | /me text in italic | lib/Mrkdwn.js:846 | none |

## Block Kit

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-356 | Header block | Bold; Markdown levels 1 to 6 get smaller | MessageBody.qml:146 | none |
| S-357 | Section block | Text with quotes and code, max 640 px, accessory at the right | MessageBody.qml:160 | none |
| S-358 | Section fields | Two-column grid | MessageBody.qml:186 | none |
| S-359 | Section image accessory | 88 px square, cropped | MessageBody.qml:204 | ws.fetchFile |
| S-360 | Context block | Small dim text and 18 px pictures in order | MessageBody.qml:226 | none |
| S-361 | Divider block | Thin line, 12 px high | MessageBody.qml:265 | none |
| S-362 | Image block | Title with emoji and size, picture up to 480 px; click opens the viewer | MessageBody.qml:270 | win.viewImage |
| S-363 | Video block | Play icon and title as a link | MessageBody.qml:435 | app.openUrl |
| S-364 | File block | Shown as dim text with a paperclip only | lib/Mrkdwn.js:559 | none |
| S-365 | Table block | Bordered, header row tinted and bold, column width by content up to 320 px, scaled to fit, left, center or right align | MessageBody.qml:344 | none |
| S-366 | Markdown block | Headings, lists, task boxes, quotes, fences, tables, rules, bold, italic, strike, code, links | lib/Mrkdwn.js:584, 615 | Mrkdwn.markdownParts |
| S-367 | Actions block | Controls in a wrapping row, 8 px gap | MessageBody.qml:296 | ws.blockAction |
| S-368 | Input block | Bold label, "(optional)", control up to 480 px, hint | MessageBody.qml:317 | none |
| S-369 | Button | Green for primary, red for danger, outlined otherwise; a URL button opens the link | BlockControl.qml:52, MessageBody.qml:478 | ws.blockAction |
| S-370 | Button with confirm | Asks first with the app's title, text and button labels | MessageBody.qml:499 | dialog confirm |
| S-371 | Overflow menu | Three-dot button; menu of options, link icon on options with URL | BlockControl.qml:76, 43 | ws.blockAction |
| S-372 | Static select | Box with value or hint and a chevron; menu of options; the pick shows at once | BlockControl.qml:91, MessageBody.qml:510 | ws.setBlockPick |
| S-373 | Users select | Dialog with searchable people; multi version with check marks and Done | MessageBody.qml:538, DlgBlockPick.qml:26 | dialog blockPick |
| S-374 | Conversations select | Same dialog with conversations and directory channels | DlgBlockPick.qml:32 | dialog blockPick |
| S-375 | Channels select | Public channels only | DlgBlockPick.qml:38 | dialog blockPick |
| S-376 | Date picker | Month calendar; a day click confirms; shows Today, Yesterday, Tomorrow or a date | MessageBody.qml:552 | dialog blockPick(date) |
| S-377 | Time picker | Dialog with a time field | MessageBody.qml:558 | dialog blockPick(time) |
| S-378 | Date-time picker | Two boxes; one dialog with calendar and time | BlockControl.qml:104, MessageBody.qml:565 | dialog blockPick(datetime) |
| S-379 | Checkboxes | Marks with label and description; each click sends the whole selection | BlockControl.qml:166, MessageBody.qml:520 | ws.blockAction |
| S-380 | Radio buttons | One choice; click sends | MessageBody.qml:528 | ws.blockAction |
| S-381 | Text input | Typed in place, one or several lines, max length and email, number or URL hints; kept until a button sends it; Enter sends if the app listens | BlockControl.qml:113, MessageBody.qml:532, 581 | ws.setBlockPick |
| S-382 | Rich text input and file input | Drawn as a box; click opens the message on Slack | BlockControl.qml:150 | app.openInBrowser |
| S-383 | Unsupported controls | External selects open the message in the browser | MessageBody.qml:574 | ws.permalink |
| S-384 | App install request | Legacy approval buttons open the App approval dialog | MessageBody.qml:481 | dialog appApproval |
| S-385 | Checkbox and radio mark | Small square or round mark shared by the block controls | BlockBox.qml:1 | none |
| S-386 | Toast: unsupported app window | If an app opens an unsupported window within 15 s of your click: "Open the message in Slack to continue." | core/Workspace.qml:1298 | none |

## Attachments and link previews

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-387 | Attachment card | Colored bar 4 px (good, warning, danger or hex), pretext, service or author with 16 px icon, linked title, text, fields, image, footer | AttachmentView.qml:26, 83 | none |
| S-388 | Attachment long text | Over 260 px it is cut at 220 px with "Show more" / "Show less" | AttachmentView.qml:125, 155 | none |
| S-389 | Attachment fields | Short fields two by two, long ones full width | AttachmentView.qml:164 | none |
| S-390 | Attachment thumbnail | 72 px at the right when there is no large image | AttachmentView.qml:145 | none |
| S-391 | Attachment image | Up to 400 px wide; click opens the viewer | AttachmentView.qml:180 | win.viewImage |
| S-392 | Attachment buttons | Legacy buttons, green, danger or secondary | AttachmentView.qml:189 | ws.attachmentAction |
| S-393 | Attachment footer | Icon, text and time "Today at 9:00 AM" | AttachmentView.qml:205 | none |
| S-394 | Remove preview | Cross in the left margin on hover, own messages only; confirmation "Remove preview?" | AttachmentView.qml:41, 72 | ws.removeAttachment |
| S-395 | Preview images preference | Images from other sites load only with the preference on; Slack's own always | MessageBody.qml:48 | app.previewImages, U.slackImageHost |
| S-396 | Shared message card | Border card with photo, name, time, "Posted in #x" or "Thread in #x", text and files; a click anywhere opens the original, except on links, pictures, files and the photo | SharedMessageView.qml:12, 42, 188 | ws.open |
| S-397 | Shared message place | Underlined on hover; Slack's own footer when the channel is not known | SharedMessageView.qml:107 | ws.open |
| S-398 | Image in a message | Max 480 x 360, minimum 60 x 40, ratio kept, rounded, placeholder icon while loading, "didn't load" on error; click opens the viewer | SlackImage.qml:7 | ws.fetchFile |

## Work objects

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-399 | Work object card | App name with menu, card up to 480 px: 32 px icon with app badge, title, subtitle, fields as label over value | WorkObjectView.qml:112 | att.work |
| S-400 | Work object title | Underlined on hover and opens the link; subtitle becomes "Open in browser" on card hover | WorkObjectView.qml:164 | app.openUrl |
| S-401 | Work object tags | Colored tag by name (green, blue, red, yellow, orange, purple) or a round photo with text | WorkObjectView.qml:80, 209 | none |
| S-402 | Work object time | "Updated 5 min ago" (updates every 30 s) or "As of today at 3:58 PM"; tooltip with the exact time | WorkObjectView.qml:39, 265 | U.updatedLabel, U.asOfLabel |
| S-403 | Work object Refresh | Link on card hover; "Refreshing…" with spinner, buttons 50%; after 10 s or an error "Failed to refresh" for 2 s | WorkObjectView.qml:46, 279 | ws.refreshUnfurl |
| S-404 | Work object hover bar: Open | Opens the link | WorkObjectView.qml:332 | app.openUrl |
| S-405 | Work object hover bar: Copy link | Toast "Link copied" | WorkObjectView.qml:334 | app.copy |
| S-406 | Work object hover bar: More actions | Menu with the app's actions, Open link and Copy link | WorkObjectView.qml:341, 69 | ws.blockAction |
| S-407 | Work object buttons | The app's primary actions at the bottom right | WorkObjectView.qml:291 | ws.blockAction |

## Snippets

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-408 | Snippet view | Title and "type · N lines"; code with line numbers, first 5 lines, max 720 px; wide lines scroll sideways | SnippetView.qml:20, 104 | none |
| S-409 | Snippet Show more | Fade gradient and pill "Show more (N lines)"; loads the full text once with a spinner | SnippetView.qml:64, 164 | ws.fetchFile |
| S-410 | Snippet Show less | Bar at the bottom while expanded | SnippetView.qml:207 | none |
| S-411 | Snippet hover: Copy snippet | Copies the full text; toast "Snippet copied" | SnippetView.qml:241 | app.copy |
| S-412 | Snippet hover: Open | Also a click on the title | SnippetView.qml:91, 242 | ws.openFile |
| S-413 | Snippet hover: Download | If downloadable | SnippetView.qml:243 | ws.saveFile |
| S-414 | Snippet hover: Copy link to file | Toast "Link copied" | SnippetView.qml:244 | app.copy |
| S-415 | Snippet load error | Toast "Couldn't load the snippet" | SnippetView.qml:48 | none |
| S-416 | Snippet types | 26: Auto Detect, Plain Text, Markdown, JavaScript, TypeScript, JSON, Python, Shell, SQL, YAML, HTML, CSS, XML, Java, Kotlin, C#, C, C++, Go, Rust, PHP, Ruby, Swift, Dart, Diff, Dockerfile | lib/Util.js:722 | U.snippetExt |

## Media viewer

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-417 | Video in a message | Cover frame (or Slack poster), pill with play and time; a click plays in place, streamed; max 480 x 360 | MediaView.qml:54, 60, 372 | ws.videoCover, ws.streamUrl |
| S-418 | Video controls | On hover: seek bar, play, time, mute, speed; always shown in the viewer | MediaView.qml:148, 420 | none |
| S-419 | Video: Expand | Button or double-click; the viewer continues at the same time and the small one pauses | MediaView.qml:119, 414 | win.viewImage |
| S-420 | Video: volume | Wheel on the speaker changes 10%; a slider in the viewer | MediaView.qml:469, 478 | none |
| S-421 | Playback speed | 0.5x, 0.75x, 1x, 1.25x, 1.5x, 1.75x, 2x with check | MediaView.qml:139 | none |
| S-422 | Media menu: Open in default app | Item | MediaView.qml:128 | ws.openFile |
| S-423 | Media menu: Download | If downloadable | MediaView.qml:129 | ws.saveFile |
| S-424 | Media menu: Copy link to file | Toast "Link copied" | MediaView.qml:130 | app.copy |
| S-425 | Audio card | 420 x 64 px: round play button, name, seek bar, "0:12 / 1:30", speed, more on hover | MediaView.qml:200 | ws.streamUrl |
| S-426 | Seek bar | Click or drag; grows from 4 to 6 px with a knob on hover | MediaView.qml:151 | none |
| S-427 | Media states | Spinner and "Loading…"; toasts "Couldn't load the file" and "Couldn't play it here: …"; without Qt Multimedia the file card shows instead | MediaView.qml:92, 114, 336 | app.canPlayMedia |
| S-428 | Image viewer | Dark backdrop 96% in all themes, fade 120 ms, fit to window without enlarging, thumbnail until the original arrives | ImageViewer.qml:23, 41, 113 | ws.fetchFile |
| S-429 | Viewer: zoom | Wheel at the cursor, pinch, + and -, buttons; up to 800% | ImageViewer.qml:124, 130, 333, 347 | none |
| S-430 | Viewer: Actual size | Click on the percent or key 1 | ImageViewer.qml:173, 476 | none |
| S-431 | Viewer: Fit to window | Button or key 0 | ImageViewer.qml:172, 485 | none |
| S-432 | Viewer: double-click | Toggles fit and at least 100% (2x the fit) | ImageViewer.qml:327 | none |
| S-433 | Viewer: pan | Drag or arrow keys (80 px) when larger than the window | ImageViewer.qml:174, 321 | none |
| S-434 | Viewer: Open in default app | Button or key O | ImageViewer.qml:178, 495 | ws.openFile |
| S-435 | Viewer: Download | Button or key D | ImageViewer.qml:179, 502 | ws.saveFile |
| S-436 | Viewer: Copy link to file | Button; toast | ImageViewer.qml:160, 509 | app.copy |
| S-437 | Viewer: close | Esc, cross or a click off the picture; focus returns | ImageViewer.qml:43, 326, 519 | none |
| S-438 | Viewer: top bar | Author photo, title, "Ana · in #x · when · 1200 × 800" | ImageViewer.qml:357 | none |
| S-439 | Viewer: video keys | Space or K play, Left and Right 5 s, J and L 10 s, M mute | ImageViewer.qml:185 | none |
| S-440 | Viewer: states | "Loading full size…" with spinner (900 ms turn), "Couldn't load the full image" | ImageViewer.qml:269 | none |

## Threads

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-441 | Thread pane header | "Thread" and the conversation name (click opens the conversation) | ThreadPane.qml:23 | ws.open |
| S-442 | Thread pane menu: reply notifications | "Get notified about new replies" / "Turn off notifications for replies" | ThreadPane.qml:55 | ws.setFollow |
| S-443 | Thread pane menu: Copy link | Toast "Link copied" | ThreadPane.qml:56 | ws.permalink |
| S-444 | Thread pane menu: Mark as read | Marks up to the last reply | ThreadPane.qml:57 | ws.markThread |
| S-445 | Close thread | Cross button, tooltip "Close  Ctrl+." | ThreadPane.qml:61 | ws.closeThread |
| S-446 | Thread parent | Shown on top, then "N replies" with a line, then replies without day dividers | ThreadPane.qml:81 | ws.repliesOf |
| S-447 | Thread reply box | Focused when a thread opens; hidden in archived, not joined or deactivated conversations | ThreadPane.qml:120, 136 | none |
| S-448 | Threads view | A card per followed thread: place (click opens the conversation at the parent), people line, parent message, replies, reply box | ThreadsView.qml:126 | ws.loadThreads |
| S-449 | Threads view: order | Unread first, then "You're up to date", then the rest; a card keeps its place after it is read | ThreadsView.qml:43, 185 | ws.threadsView |
| S-450 | Threads view: people line | "Ana, Bruno, and you", "X and 3 others" | ThreadsView.qml:470 | Model.people |
| S-451 | Threads view: Show N more replies | Loads and shows all replies | ThreadsView.qml:316 | ws.fetchReplies |
| S-452 | Threads view: New line | Red line before the first unread reply; stays after reading | ThreadsView.qml:160, 412 | none |
| S-453 | Threads view: auto read | An unread card on screen for 1200 ms with the window focused is marked read | ThreadsView.qml:174 | ws.markThread |
| S-454 | Threads view: reply box | A composer without toolbar in each card; hidden if archived or not joined; the sent reply appears in the card | ThreadsView.qml:66, 376 | ws.send |
| S-455 | Threads view: Open in thread | Button at the right of the title | ThreadsView.qml:289 | ws.openThread |
| S-456 | Threads view: Refresh | Header button | ThreadsView.qml:100 | ws.loadThreads |
| S-457 | Threads view: states | "Loading threads…"; "Tend to your threads" with a text when empty | ThreadsView.qml:430 | none |

## Composer

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-458 | WYSIWYG document | Text shows as it will look: marks, lists, quotes, code blocks, links, pills and emoji pictures; sent as rich_text blocks with markup as text | Composer.qml:12, 351 | RichDoc.toBlocks, ws.send |
| S-459 | Markdown while typing | Slack markdown becomes formatting as typed; undo first removes only the formatting | Composer.qml:270 | RichDoc.autoformat |
| S-460 | Placeholder | "Message #x", "Message <name>", "Reply…"; hidden on a list, quote or code line | Composer.qml:762, 1098 | none |
| S-461 | Box height | 40 to 260 px, then scrolls | Composer.qml:753 | none |
| S-462 | Box focus border | Border goes from 17% to 30% text color | Composer.qml:79 | none |
| S-463 | Send with Enter | Enter sends; in a code block Enter is a new line and Ctrl+Enter sends | Composer.qml:844 | ws.send |
| S-464 | New line | Shift+Enter; keeps list, quote or code; on an empty item it ends the list | Composer.qml:465 | none |
| S-465 | Key hint | Under the box at the right once text exists: "Shift + Enter to add a new line", or "Ctrl + Enter to send" in code | Composer.qml:1047 | none |
| S-466 | Send button | Accent when there is text or a file, else dim; tooltip "Send now  Enter" | Composer.qml:993 | ws.send |
| S-467 | Schedule: Tomorrow at 9:00 | Arrow beside send, hidden with files attached | Composer.qml:1091 | ws.schedule |
| S-468 | Schedule: Next Monday at 9:00 | Same menu | Composer.qml:1092 | ws.schedule |
| S-469 | Schedule: In 1 hour | Same menu | Composer.qml:1093 | ws.schedule |
| S-470 | Schedule: In 3 hours | Same menu | Composer.qml:1094 | ws.schedule |
| S-471 | Bold | Button and Ctrl+B or Alt+B | Composer.qml:642, 869 | box.toggleMark(b) |
| S-472 | Italic | Button and Ctrl+I | Composer.qml:643, 870 | box.toggleMark(i) |
| S-473 | Underline | Button only | Composer.qml:644 | box.toggleMark(u) |
| S-474 | Strikethrough | Button and Ctrl+Shift+X or Alt+X | Composer.qml:645, 871 | box.toggleMark(x) |
| S-475 | Link | Button and Ctrl+Shift+U; opens Add link, uses the selection | Composer.qml:647, 415 | dialog link |
| S-476 | Numbered list | Button and Ctrl+Shift+7 | Composer.qml:648, 876 | box.toggleKind(ol) |
| S-477 | Bulleted list | Button and Ctrl+Shift+8 | Composer.qml:649, 875 | box.toggleKind(ul) |
| S-478 | Quote | Button and Ctrl+Shift+9 | Composer.qml:651, 874 | box.toggleKind(q) |
| S-479 | Code | Button and Ctrl+Shift+C or Alt+C | Composer.qml:652, 873 | box.toggleMark(c) |
| S-480 | Code block | Button and Ctrl+Alt+Shift+C | Composer.qml:653, 872 | box.toggleKind(pre) |
| S-481 | Toolbar state | Active format lit; marks and link dimmed in a code block; icons fainter without focus | Composer.qml:638, 665 | box.marks |
| S-482 | Toolbar overflow | Formats that do not fit go under "…" ("More formatting") | Composer.qml:656, 691 | none |
| S-483 | Show or hide formatting | "Aa" button, underlined when shown; saved as `composerToolbar` (default on) | Composer.qml:39, 937 | app.setSetting |
| S-484 | Bottom bar: + (Attach) | Menu with the two items below | Composer.qml:938 | none |
| S-485 | Attach menu: Text snippet | Hint Ctrl+Shift+Enter; typed text becomes the content | Composer.qml:557, 550 | dialog snippet |
| S-486 | Attach menu: Upload from your computer | Hint Ctrl+U; system file chooser, several files | Composer.qml:558, 534 | U.filePicker |
| S-487 | Bottom bar: Emoji | Opens the picker and inserts at the cursor | Composer.qml:950 | win.emojiPicker |
| S-488 | Bottom bar: Mention someone | Inserts "@" (with a space if needed) and opens suggestions | Composer.qml:952, 444 | none |
| S-489 | Bottom bar: Run a shortcut | Types "/" when the box is empty | Composer.qml:954, 936 | none |
| S-490 | Bottom bar overflow | What does not fit goes under "…" ("More") | Composer.qml:926, 956 | none |
| S-491 | Ctrl+Shift+Enter | Create a snippet | Composer.qml:843 | dialog snippet |
| S-492 | Ctrl+U | Choose files | Composer.qml:878 | U.filePicker |
| S-493 | Paste image | Ctrl+V with png, jpeg, gif or webp attaches it | Composer.qml:613 | box.addFile |
| S-494 | Paste text | Markup in pasted text is formatted; stays plain inside code; paste from the box itself keeps formats | Composer.qml:520 | RichDoc.fromMarkup |
| S-495 | Attached files tray | 64 px previews for images, cards with name for others, remove cross; max 10 files, no duplicates | Composer.qml:709, 577 | none |
| S-496 | Undo and redo | Ctrl+Z, Ctrl+Shift+Z, Ctrl+Y; up to 100 steps; typing within 1200 ms is one step | Composer.qml:319, 865 | none |
| S-497 | Copy and cut | Plain text for other apps, formatted inside the box | Composer.qml:509 | app.copy |
| S-498 | Backspace at line start | Removes list, quote or code from the line; a nested item goes out one level first | Composer.qml:477 | none |
| S-499 | Tab and Shift+Tab in lists | Change the level | Composer.qml:487 | none |
| S-500 | Down out of a block | Down on the last line of a final code block or quote adds a plain line | Composer.qml:496 | none |
| S-501 | Pills are atomic | The cursor never stops inside a mention pill | Composer.qml:252 | RichDoc.snap |
| S-502 | Typed references | @here, @channel, @everyone and #channel typed by hand become real references when sent | Composer.qml:123 | RichDoc.refs |
| S-503 | Animated emoji in the box | GIFs play while in view and on screen | Composer.qml:812 | none |
| S-504 | Input method support | Text is not redrawn during IME composition | Composer.qml:188, 781 | none |
| S-505 | Drafts | Saved 500 ms after typing, per conversation and per thread; restored on open | Composer.qml:155, 168 | ws.setDraft, ws.draft |
| S-506 | Failed send restores text | If the send fails and the box is empty, the text comes back | Composer.qml:174 | ws.restoreText |
| S-507 | Typing event | Sent while typing non-empty text | Composer.qml:315 | ws.sendTyping |
| S-508 | Ctrl+Up | Edits your last message from the empty box; plain Up does that where no list is above | Composer.qml:855 | ws.lastMine |
| S-509 | Esc in the box | Marks the conversation as read; in a thread it closes the thread | Composer.qml:879 | ws.markRead, ws.closeThread |
| S-510 | Also send to channel | Check box in threads: "Also send to #x"; reset after sending | Composer.qml:884, 389 | ws.send(broadcast) |
| S-511 | Edit mode | Cancel and Save buttons, Esc cancels, no toolbars; unchanged text is not sent; keyboard returns to where it was | Composer.qml:358, 982 | ws.editMessage |
| S-512 | Emptied edit | Saving an empty edit asks to delete the message | Composer.qml:361 | win.confirmDelete |
| S-513 | Note mode | Used by Forward: no files, drafts, send button or commands; Enter submits | Composer.qml:42, 354 | none |
| S-514 | Autoformat: marks | Closing `*`, `_`, `~` or backtick after text gives bold, italic, strike or code; not next to spaces or letters | lib/RichDoc.js:708 | RichDoc.autoformat |
| S-515 | Autoformat: lists and quote | `- `, `* `, `• `, `1. `, `1) ` or `> ` at the line start | lib/RichDoc.js:732 | RichDoc.autoformat |
| S-516 | Autoformat: emoji | `:name:` becomes the picture; `:skin-tone-3:` after an emoji sets its tone | lib/RichDoc.js:744 | RichDoc.autoformat |
| S-517 | Autoformat: code block | Three backticks open a code block, or leave it when typed inside | lib/RichDoc.js:773 | RichDoc.autoformat |
| S-518 | Toast: scheduled | "Scheduled for <day> <time>" | core/Workspace.qml:2277 | ws.schedule |
| S-519 | Toast: not sent | "Not sent: <reason>" | core/Workspace.qml:2295 | ws.sendFailed |
| S-520 | Toast: unknown command | "/x is not a valid command…", tells you to put a space first to send it as text | core/Workspace.qml:2417 | ws.runSlash |
| S-521 | Toast: message sent by command | "✓ Sent to <person>" | core/Workspace.qml:2468 | ws.runSlash |
| S-522 | Toast: upload | "Some files didn't upload" | core/Workspace.qml:2559 | ws.upload |

## Autocomplete

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-523 | Popup | Above the box, max 480 px wide, list max 300 px, title line; selected row in accent with "Enter" at the right | Autocomplete.qml:12, 194 | none |
| S-524 | Autocomplete keys | Up and Down wrap; Enter or Tab picks; Esc dismisses until the token changes | Composer.qml:837, Autocomplete.qml:37 | none |
| S-525 | Emoji suggestions | `:` plus 2 characters; up to 20; matched letters lit; frequent ones ranked | Autocomplete.qml:60, 120 | Emoji.search |
| S-526 | People suggestions | `@` plus up to three words; 8 people by rank, bots last, photo with presence and real name | Autocomplete.qml:61, 76 | U.rank |
| S-527 | Broadcast suggestions | @here, @channel, @everyone with descriptions, in channels only | Autocomplete.qml:91 | none |
| S-528 | Channel suggestions | `#`; 8 not archived channels by rank | Autocomplete.qml:98 | none |
| S-529 | Command suggestions | `/` at the start; up to 10 with usage and description; in threads only allowed commands; a fixed list before Slack's loads | Autocomplete.qml:109 | ws.commands |

## Emoji picker and emoji

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-530 | Add emoji: image | System chooser or drop on either preview; only png, jpg, gif; previews on light and dark 84 px squares, GIF plays; "Change image" when set | DlgAddEmoji.qml:30, 103 | U.filePicker |
| S-531 | Add emoji: name | Taken from the file name until you type; lowercase, spaces to _, colons drawn around it, max 100 | DlgAddEmoji.qml:28, 186 | none |
| S-532 | Add emoji: checks | "Names can only have lowercase letters, numbers, - and _." and "There's already an emoji with that name." | DlgAddEmoji.qml:57 | Emoji.standard |
| S-533 | Add emoji: Save | Disabled without image and name; "Saving…"; toast "Added :name:"; server error in red | DlgAddEmoji.qml:54, 235 | ws.addEmoji |
| S-534 | Emoji picker | Card 360 x 424 px above the button, below or beside if no room, centered without a button; closes on a pick, Esc or a click outside and gives the focus back | EmojiPicker.qml:66, 109, 334 | win.emojiPicker |
| S-535 | Emoji picker: search | Up to 60 results, first one selected; "No emoji found for “x”"; Ctrl+U clears | EmojiPicker.qml:225, 358, 557 | Emoji.search |
| S-536 | Emoji picker: categories | Tabs Frequent, Smileys, People, Nature, Food, Travel, Activities, Objects, Symbols, Flags, Custom; a click glides to the section | EmojiPicker.qml:155, 249, 415 | Emoji.catalogue |
| S-537 | Emoji picker: sticky title | The section title stays on top and the next one pushes it up | EmojiPicker.qml:264, 577 | none |
| S-538 | Emoji picker: frequent | Two rows (min 16): your most used, filled with Slack's usual ones | EmojiPicker.qml:192 | ws.frequentEmoji |
| S-539 | Emoji picker: keys | Arrows move, Tab and Shift+Tab step and wrap, PageUp and PageDown flick, Enter picks, Esc closes the tone card first | EmojiPicker.qml:285, 370 | none |
| S-540 | Emoji picker: skin tone | Hand button opens six tones (Default to Dark) with tooltips; saved as `skinTone` (default 0) | EmojiPicker.qml:388, 675 | app.setSetting |
| S-541 | Emoji picker: preview | Emoji 34 px, `:name:`, other names and description, "Custom emoji" or "Alias of :x:"; hint text when none | EmojiPicker.qml:603 | Emoji.entry |
| S-542 | Emoji picker: Add Emoji | Button only if you may add emoji | EmojiPicker.qml:661 | dialog addEmoji |
| S-543 | Emoji picker: Slack set only | Emoji newer than Unicode 15.0 are not offered | EmojiPicker.qml:139 | none |
| S-544 | Emoji usage count | Each pick raises the emoji's rank | EmojiPicker.qml:101 | ws.bumpEmoji |
| S-545 | Emoji picture | Slack picture or system glyph by preference; custom image; GIF plays in view; decoded at 32, 48, 64, 96 or 128 px; name text if unknown | EmojiIcon.qml:18 | Emoji.resolve |

## Search

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-546 | Search card | Drops from the top bar over a dim window: fade 140 ms, slide 10 px in 160 ms OutCubic; 78% of the width (760 to 1560), 90% of the height | SearchOverlay.qml:806, 819 | none |
| S-547 | Search tabs | All, Messages, Channels, People with counts; Alt+1 to Alt+4, Tab and Shift+Tab | SearchOverlay.qml:41, 921, 658 | none |
| S-548 | Search initial tab | Opens on Messages when the text starts with in: or from: | SearchOverlay.qml:71 | none |
| S-549 | Quick switcher | Without text: up to 20 "Recent": last visited (8), unread, then latest; People tab shows recent DMs | SearchOverlay.qml:307, 335 | ws.backStack |
| S-550 | Search local match | Channels and people as you type, accent-insensitive: whole name, start, word starts, initials, inside a word, one typo (4+ letters, when under 40 matches) | SearchOverlay.qml:131, 219 | U.rank |
| S-551 | Search ranking | Best match kind first, then latest activity; archived and deactivated last; you first on your own name; the better of People and Channels leads in All | SearchOverlay.qml:259, 301 | none |
| S-552 | Search in All | Shows 3 people and 5 channels, then "+N more · Alt+N" | SearchOverlay.qml:489 | none |
| S-553 | Search limits | 150 rows per tab with "Keep typing to narrow it down"; 50 channels not joined | SearchOverlay.qml:272, 527 | none |
| S-554 | Search messages | From 2 characters, 300 ms after typing; prefix search is tried again if nothing is found; results cached per query (64) | SearchOverlay.qml:50, 355, 378 | ws.searchMessages |
| S-555 | Search in a conversation | in:#x or in:@x also shows "Recent messages in #x" by word prefix, before Slack's results | SearchOverlay.qml:401, 437 | ws.searchInline |
| S-556 | Search modifiers | in:, from:, has:, before:, after: go to Slack as typed | SearchOverlay.qml:1467 | ws.searchMessages |
| S-557 | Search sort: Most recent | Default; saved as `searchSort` | SearchOverlay.qml:1024 | app.setSetting |
| S-558 | Search sort: Most relevant | Menu item; Ctrl+S toggles both | SearchOverlay.qml:1025, 656 | app.setSetting |
| S-559 | Search more pages | Next page when within 5 rows or 240 px of the end; "Loading more…" | SearchOverlay.qml:457 | ws.searchMessages |
| S-560 | Search result: channel | 36 px row: icon, name with match lit, "(archived, not a member)", members, badge, last time | SearchOverlay.qml:1159 | none |
| S-561 | Search result: person | 46 px row: photo with presence, name, status emoji, real name or "App", title, "Deactivated account" | SearchOverlay.qml:1224 | none |
| S-562 | Search result: message | Photo, author, place, "in a thread", time, 3 lines with matches highlighted, cut near the first match | SearchOverlay.qml:1302, 685 | Mrkdwn.highlight |
| S-563 | Search mouse | First click selects (wide card), second click or double-click opens; in a narrow card one click opens | SearchOverlay.qml:622 | none |
| S-564 | Search keys | Up, Down, PageUp, PageDown move; Enter opens; Esc clears then closes; Ctrl+U clears; Ctrl+K, Ctrl+T, Ctrl+G close | SearchOverlay.qml:639 | none |
| S-565 | Search open result | Message: jumps and flashes (thread hits open the thread); channel; person opens the DM, a deactivated person the archives or profile | SearchOverlay.qml:604 | ws.open, ws.openDm |
| S-566 | Search preview pane | From 700 px width, 54% at the right, 150 ms delay, 48 cached | SearchOverlay.qml:43, 743, 1396 | none |
| S-567 | Search preview: message | Context messages with the hit in yellow, scrolled to a third; "Jump to message" or "Open thread" | SearchOverlay.qml:1606 | ws.context |
| S-568 | Search preview: conversation | Icon, name, members, topic, description, latest 8 messages; "Open" or "View channel" | SearchOverlay.qml:1705 | conversations.history |
| S-569 | Search preview: Join channel | Public channels not joined and not archived | SearchOverlay.qml:1814 | ws.join |
| S-570 | Search preview: person | Photo 96 px, name, title, presence, local time, status, latest messages; "Message" or "View archives" | SearchOverlay.qml:1886 | ws.profile |
| S-571 | Search preview: View profile | Button | SearchOverlay.qml:2044 | ws.profileUser |
| S-572 | Search states | "Searching…" pulses 700 ms, "No messages match", "No channels match", "No one matches", "Nothing else matches the whole words", error in red in the footer | SearchOverlay.qml:519, 1450 | none |
| S-573 | Search footer | Key hints that follow the state | SearchOverlay.qml:1413 | none |
| S-574 | Search clear and Esc buttons | Cross clears the text; "Esc" keycap closes; focus goes back to the composer | SearchOverlay.qml:90, 885 | win.focusComposer |

## Files

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-575 | Image file in a message | Name above, thumbnail fetched with the session; click opens the viewer | FileList.qml:42 | ws.fetchFile, win.viewImage |
| S-576 | File card | 380 x 58, type icon, bold name, "type · size"; click opens it | FileList.qml:71 | ws.openFile |
| S-577 | File card hover: Open | Button | FileList.qml:150 | ws.openFile |
| S-578 | File card hover: Download | If downloadable | FileList.qml:151 | ws.saveFile |
| S-579 | File card hover: Copy link to file | Toast "Link copied" | FileList.qml:152 | app.copy |
| S-580 | File opening progress | Spinner, "Downloading 40% · 1 MB of 3 MB" and a 3 px bar at the bottom | FileList.qml:125, 154 | ws.downloadState |
| S-581 | Upload progress card | 68 px card with a 6 px bar (180 ms animation), percent and bytes; "Sending…" when all bytes are up | FileList.qml:105, 123 | ws.downloadState |
| S-582 | Cancel upload | Cross button; disabled with "Already sending, can't be canceled" at the end | FileList.qml:131 | ws.cancelUpload |
| S-583 | Partial file completed | A file that came without type data is completed from Slack | FileList.qml:30 | ws.completeFile |
| S-584 | File type icon | Colored rounded square: canvas, PDF ribbon, X for Excel, sheet grid, P, slides, W, doc, list; neutral glyph for others | FileTypeIcon.qml:10 | U.fileKind |
| S-585 | Files tab | Fills the panel: files you can see, 60 px rows with type icon, title, "Owner · Last viewed … · 2 min read" | FilesList.qml:18, 141, 350 | ws.loadFiles |
| S-586 | Files filter: All | Default chip | FilesList.qml:253 | ws.fileList(all) |
| S-587 | Files filter: Created by you | Own query | FilesList.qml:254 | ws.fileList(mine) |
| S-588 | Files filter: Shared with you | Files of others | FilesList.qml:255, 78 | ws.fileList(all) |
| S-589 | Files filter: Types | Menu: All types, Canvases, Lists, Documents, PDFs, Spreadsheets, Presentations, Images, Audio and video, Other | FilesList.qml:50, 266 | none |
| S-590 | Files sort | Recently viewed (default), Recently updated, Recently created, Name; saved as `filesSort`; the subtitle date follows it | FilesList.qml:63, 279 | app.setSetting |
| S-591 | Files search | Loaded files with the words show at once, Slack's search after 300 ms; matches lit in titles; Enter searches now; Esc or the cross clears | FilesList.qml:113, 206 | ws.searchFiles |
| S-592 | Files paging | Next page at the end; pages are added until 30 files match a filter (max page 10); "Loading…" or "Searching…" at the end | FilesList.qml:98, 333 | ws.loadFiles |
| S-593 | Files: Refresh | Header button | FilesList.qml:183 | ws.loadFiles |
| S-594 | Files: click | Canvas, list and external files open in the browser, images in the viewer, others in the default app | FilesList.qml:541 | ws.openFile, win.viewImage |
| S-595 | Files hover: Download / Open in browser | Download when possible, else the browser | FilesList.qml:427 | ws.saveFile |
| S-596 | Files hover: Star / Unstar | A starred file keeps its yellow star without hover | FilesList.qml:434 | ws.setFileStar |
| S-597 | Files hover: More actions | Opens the menu; also right-click | FilesList.qml:442, 549 | none |
| S-598 | Files menu: Open | Item | FilesList.qml:552 | ws.openFile |
| S-599 | Files menu: Open in browser | Item | FilesList.qml:554 | app.openUrl |
| S-600 | Files menu: Copy link | Toast "Link copied" | FilesList.qml:556 | app.copy |
| S-601 | Files menu: Download | Only when downloadable | FilesList.qml:557 | ws.saveFile |
| S-602 | Files menu: Star / Unstar | Item | FilesList.qml:559 | ws.setFileStar |
| S-603 | Files rail card | Up to 30 files by last view, 52 px rows "Updated 2 h ago", switch "Starred" saved as `filesPeekStarred`; opening a file closes the card | FilesList.qml:24, 89, 172 | ws.loadStars |
| S-604 | Files empty states | "No files match “x”", "No starred files", "No files of this type", "You haven't created any files yet", "Nothing shared with you yet", "No files yet", with help text; error text | FilesList.qml:455 | none |
| S-605 | Toast: saved file | "Saved to <path>" or the error | core/Workspace.qml:2719 | ws.saveFile |
| S-606 | Toast: open file | "Opening <name>…" or "Couldn't open the file" | core/Workspace.qml:2749, 2752 | ws.openFile |
| S-607 | Risky file types | A file that can run programs is shown in its folder, not opened, with a toast | core/Workspace.qml:2761 | ws.openLocal |

## Downloads

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-608 | Downloads card | Card of 340 px in the window corner for each saved file: spinner, name, bar (180 ms), "40% · 1 MB of 3 MB" | DownloadsCard.qml:17, 77 | app.saveState |
| S-609 | Downloads card: done | "Downloaded" with "Show in folder" (file selected in the file manager) | DownloadsCard.qml:107 | ws.showInFolder |
| S-610 | Downloads card: failed | Red icon and the error text | DownloadsCard.qml:25, 97 | none |
| S-611 | Downloads card: auto close | After 20 s, or 12 s if failed; waits while the mouse is on it | DownloadsCard.qml:34 | app.saveDismiss |
| S-612 | Downloads card: close | Cross; while running "Hide (it keeps downloading)" | DownloadsCard.qml:129 | app.saveDismiss |

## DMs

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-613 | DMs tab | All DMs and group DMs, latest first, 66 px rows: photo with presence (two photos for a group), name, time, last message; bold when unread, red count | DmsList.qml:35, 177 | ws.lastMsgs, ws.fetchLast |
| S-614 | DMs: preview prefix | "You: …" for yours, first name for groups | DmsList.qml:381 | Mrkdwn.flat |
| S-615 | DMs: Find a DM | Ranked filter; Esc clears; "No DMs match “x”" | DmsList.qml:110, 351 | U.rank |
| S-616 | DMs: Unreads | Chip that keeps only unread and the current one; saved as `dmsUnreadsOnly` (rail card: `dmsPeekUnreads`) | DmsList.qml:24, 125, 373 | app.setSetting |
| S-617 | DMs: New message | Compose button, Ctrl+N | DmsList.qml:87 | dialog newMessage |
| S-618 | DMs: middle-click | Marks the row as read | DmsList.qml:331 | ws.markRead |
| S-619 | DMs: narrow | Under 150 px only 52 px photos with badge and name tooltip | DmsList.qml:21, 254 | none |
| S-620 | DMs menu: Mark as read | Disabled if already read | DmsList.qml:392 | ws.markRead |
| S-621 | DMs menu: View profile | One-to-one DM | DmsList.qml:393 | ws.profileUser |
| S-622 | DMs menu: View members | Group DM | DmsList.qml:394 | dialog details(members) |
| S-623 | DMs menu: Star conversation / Remove from starred | Toggle | DmsList.qml:395 | ws.setStar |
| S-624 | DMs menu: Copy link | Toast "Link copied" | DmsList.qml:398 | app.copy |
| S-625 | DMs menu: Close conversation | Item | DmsList.qml:400 | ws.closeDm |
| S-626 | DMs: empty states | "You're all caught up", "No direct messages yet" with a text | DmsList.qml:340 | none |
| S-627 | Lists frozen off screen | DMs and Activity do not rebuild while the window is not visible; they catch up when shown | DmsList.qml:31, ActivityList.qml:86 | app.onScreen |

## Activity

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-628 | Activity tab | Slack's feed, newest first, by day (no title for today); photo, name, time, text up to 3 lines, place; reaction emoji on the photo corner; blue dot and count when unread | ActivityList.qml:124, 170, 430 | ws.activityFeed |
| S-629 | Activity filter: All | Mentions, threads, reactions, app DMs, DMs and channel invites | ActivityList.qml:38, 250 | ws.activityFeed |
| S-630 | Activity filter: DMs | Only DMs | ActivityList.qml:251 | ws.activityFeed |
| S-631 | Activity filter: Mentions | You, your group, @channel, @everyone, keywords, mentions in channels not joined | ActivityList.qml:36, 252 | ws.activityFeed |
| S-632 | Activity filter: Threads | Thread replies with "N new" | ActivityList.qml:253 | ws.activityFeed |
| S-633 | Activity filter: Recent channels | Not muted channels by newest message | ActivityList.qml:158, 254 | ws.recentChannels |
| S-634 | Activity tabs: fold | When they do not fit, the inactive ones show only an icon with tooltip; a red dot marks unread | ActivityList.qml:265, 289, 325 | ws.activityUnread |
| S-635 | Activity: Unreads | Chip; saved as `activityUnreadsOnly` (rail card: `activityPeekUnreads`) | ActivityList.qml:28, 368 | app.setSetting |
| S-636 | Activity: click | Opens the message (in its thread if so), marks the entry as read and keeps it selected | ActivityList.qml:680 | ws.open, ws.markActivity |
| S-637 | Activity: more pages | The next page loads at the end of the list; "Loading…" | ActivityList.qml:415 | ws.activityFeed |
| S-638 | Activity: live refresh | First page is read again 3 s after counts change, only while one page is shown | ActivityList.qml:89, 93 | ws.countsRev |
| S-639 | Activity: Refresh | Button in the header, or a click on the active filter | ActivityList.qml:231, 347 | ws.activityFeed |
| S-640 | Activity menu: Open | Item | ActivityList.qml:694 | ws.open |
| S-641 | Activity menu: Open thread | Only for thread entries | ActivityList.qml:696 | ws.openThread |
| S-642 | Activity menu: Mark as read | When unread; for a recent channel it marks the channel | ActivityList.qml:698 | ws.markActivity, ws.markRead |
| S-643 | Activity menu: Mark as unread | When read; not for recent channels | ActivityList.qml:700 | ws.markActivity |
| S-644 | Activity menu: Copy link | Toast | ActivityList.qml:702 | ws.permalink |
| S-645 | Activity: relative time | "just now", "45 mins", "3 hours", then the short date | ActivityList.qml:196 | U.shortStamp |
| S-646 | Activity: empty states | One title and text per filter, "You're all caught up", the error text, "Loading…" | ActivityList.qml:624 | none |

## Later

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-647 | Later tab: In progress | Saved messages, newest saved first: photo, place, author, text up to 3 lines, saved time; count in the tab | LaterList.qml:29, 154 | ws.savedItems, ws.fetchOne |
| S-648 | Later tab: Archived | The tab exists but is always empty ("Nothing archived") | LaterList.qml:36, 341 | none |
| S-649 | Later: due time | "Due today at", "Due tomorrow at", "Due …" in yellow; "Overdue · …" in red | LaterList.qml:257, 369 | U.relative |
| S-650 | Later: gone message | "This message is no longer available."; "Loading…" meanwhile | LaterList.qml:245 | ws.oneMsgs |
| S-651 | Later: open | A click opens the message, in its thread if so | LaterList.qml:380 | ws.open |
| S-652 | Later hover: Mark complete | Removes the saved mark | LaterList.qml:304, 388 | ws.toggleSaved |
| S-653 | Later hover: Open | Button | LaterList.qml:311 | ws.open |
| S-654 | Later hover: More actions | Opens the menu; also right-click | LaterList.qml:317, 392 | none |
| S-655 | Later menu: Open | Item | LaterList.qml:396 | ws.open |
| S-656 | Later menu: Mark complete | Item | LaterList.qml:397 | ws.toggleSaved |
| S-657 | Later menu: Remind me about this | In 20 minutes, In 1 hour, In 3 hours, Tomorrow, Next week | LaterList.qml:399 | ws.remind |
| S-658 | Later menu: Copy link | Toast | LaterList.qml:407 | ws.permalink |
| S-659 | Later menu: Copy message | Toast "Message copied" | LaterList.qml:408 | Mrkdwn.flat |
| S-660 | Later: Refresh | Header button; also read on open | LaterList.qml:27, 55 | ws.loadSaved |
| S-661 | Later: empty state | "Save it for later" with help text | LaterList.qml:330 | none |

## Drafts

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-662 | Drafts & sent view | Two tabs, "Drafts N" and "Sent"; rows with photo or channel mark, name, "in a thread", 2 lines of text | DraftsView.qml:73, 112 | ws.drafts, ws.sentLog |
| S-663 | Draft: open | A click opens the conversation or thread and puts the focus in the box | DraftsView.qml:321 | ws.open |
| S-664 | Draft hover: Edit message | Button | DraftsView.qml:265 | ws.open |
| S-665 | Draft hover: Delete draft | Red on hover, no confirmation; toast "Draft deleted" | DraftsView.qml:271, 326 | ws.setDraft |
| S-666 | Draft menu: Edit message, Copy text, Delete draft | Right-click, three items; copy says "Copied" | DraftsView.qml:344 | ws.setDraft |
| S-667 | Sent list | Messages sent from this app, with time | DraftsView.qml:38 | ws.sentLog |
| S-668 | Sent hover: Go to message, Copy text | Two buttons; a click on the row also goes to the message | DraftsView.qml:267, 332 | ws.open |
| S-669 | Sent menu: Go to message, Copy text, Copy link | Right-click, three items | DraftsView.qml:350 | ws.permalink |
| S-670 | Drafts: New message | Header button, Ctrl+N | DraftsView.qml:62 | dialog newMessage |
| S-671 | Drafts: empty states | "No drafts" and "Nothing sent yet", each with a text | DraftsView.qml:284 | none |

## Profile

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-672 | Profile pane | Right pane "Profile" (or "App"): photo up to 280 px, name, status emoji, APP tag, real name, title; closes with the cross or Ctrl+. | ProfilePane.qml:12, 139 | ws.profile |
| S-673 | Profile: photo click | Opens the original in the viewer | ProfilePane.qml:196 | win.viewImage |
| S-674 | Profile: presence | "Active" or "Away" with dot; "Notifications paused" line (with time for you) | ProfilePane.qml:302, 324 | ws.isActive, ws.isPaused |
| S-675 | Profile: status | Emoji, text and "until …" | ProfilePane.qml:343 | ws.statusOf |
| S-676 | Profile: local time | "15:20 local time · 3 hours behind", updated every 30 s; tooltip with the zone name | ProfilePane.qml:117, 372 | none |
| S-677 | Profile: Message | Not for you nor deactivated | ProfilePane.qml:399 | ws.openDm |
| S-678 | Profile: Open app | For apps with a bot user; opens its DM | ProfilePane.qml:402 | ws.openDm |
| S-679 | Profile: Edit profile | Only yours | ProfilePane.qml:406 | dialog profileEdit |
| S-680 | Profile: Set a status | Only yours | ProfilePane.qml:413 | dialog status |
| S-681 | Profile: VIP | Toggle with yellow star; VIP messages notify even while paused | ProfilePane.qml:420 | ws.setVip |
| S-682 | Profile: Email address | Click copies; toast "Email copied" | ProfilePane.qml:463 | app.copy |
| S-683 | Profile: Phone | Click copies; toast | ProfilePane.qml:471 | app.copy |
| S-684 | Profile: Username | Click copies; toast "Copied" | ProfilePane.qml:502 | app.copy |
| S-685 | Profile: Time zone | Text row | ProfilePane.qml:511 | none |
| S-686 | Profile: Member ID or Bot ID | Click copies; toast | ProfilePane.qml:519 | app.copy |
| S-687 | Profile: app description | Text the app gives; a webhook app has no DM, VIP or page | ProfilePane.qml:288, 397 | ws.appProfile |
| S-688 | Profile: deactivated | "Deactivated account" tag; no presence nor message | ProfilePane.qml:206 | none |
| S-689 | Profile: states | "Loading…"; toast "Couldn't load this app's profile." closes the pane | ProfilePane.qml:89, 232 | none |
| S-690 | Profile menu: Message / Open app | More button | ProfilePane.qml:624 | ws.openDm |
| S-691 | Profile menu: Edit profile | Only yours | ProfilePane.qml:626 | dialog profileEdit |
| S-692 | Profile menu: View messages from X | Opens search with from:@handle; not for apps | ProfilePane.qml:627 | win.search |
| S-693 | Profile menu: Copy member ID / Copy bot ID | Toast | ProfilePane.qml:630 | app.copy |
| S-694 | Profile menu: Copy email address | Disabled without email; not for apps | ProfilePane.qml:632 | app.copy |
| S-695 | Profile menu: Copy link to profile | Toast | ProfilePane.qml:636 | app.copy |
| S-696 | Profile menu: View in browser | Slack page of the person | ProfilePane.qml:637 | app.openUrl |

## Channel details

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-697 | Details dialog | 640 px card: title with # or lock, star, notifications pill, tabs About, Members, Settings; group DMs have only Members; a 1:1 DM opens the profile instead | DlgDetails.qml:12, 51 | ws.convInfo |
| S-698 | Details: Alt+1, Alt+2, Alt+3 | Go to About, Members, Settings | DlgDetails.qml:502 | none |
| S-699 | Details: Star button | Toggles; yellow when on | DlgDetails.qml:537 | ws.setStar |
| S-700 | Details: notifications pill | Menu "Notify you about…": All new messages, Mentions, Mute, with check; the pill shows the level; not for groups or archived | DlgDetails.qml:219, 555 | ws.setNotify |
| S-701 | Details: Archived pill | Yellow, in place of the notifications pill | DlgDetails.qml:591 | conv.archived |
| S-702 | Details: not found and loading | "Loading…", "Conversation not found" and a text that it may be gone or not accessible | DlgDetails.qml:46, 513 | none |
| S-703 | About: Channel name | Edit in place: lowercase, no spaces, max 80; Enter saves, Esc cancels; toast "Channel renamed" | DlgDetails.qml:143, 1461 | ws.rename |
| S-704 | About: Topic | Rendered with links, pills and emoji; "Add a topic" when empty; edit box up to 140 px, Enter saves, Shift+Enter new line, Esc cancels; toast "Topic saved" | DlgDetails.qml:149, 1489 | ws.setTopic |
| S-705 | About: Description | Same editor; "Add a description"; toast "Description saved" | DlgDetails.qml:154 | ws.setPurpose |
| S-706 | About: read-only when archived | No Edit; empty values show "None" | DlgDetails.qml:122, 1449 | none |
| S-707 | About: links in text | People open the profile, channels open, other links go to the browser | DlgDetails.qml:108 | ws.open, app.openUrl |
| S-708 | About: Created by | Name and full date | DlgDetails.qml:686 | conv.creator |
| S-709 | About: Leave channel | Red row; not for the general channel, archived or not joined; a private channel asks first in place; toast "You left #x" | DlgDetails.qml:163, 712 | ws.leave |
| S-710 | About: Channel ID | With a copy button; toast "Channel ID copied" | DlgDetails.qml:770 | app.copy |
| S-711 | Members: list | Photo with presence, name, status emoji, "(you)", "Channel Manager" tag, title or real name; tab shows the count; deactivated people hidden | DlgDetails.qml:311, 838 | ws.members |
| S-712 | Members: Find members | Ranked search; also lists people not in the channel (max 30) under "Not in this channel"; Esc clears; "No matches" | DlgDetails.qml:317, 802 | none |
| S-713 | Members: keys | Up and Down move over people, Enter opens the profile | DlgDetails.qml:355, 809 | ws.profileUser |
| S-714 | Members: Add to Channel | Button on a person who is not in the channel; "Adding…"; toast | DlgDetails.qml:489, 991 | ws.invite |
| S-715 | Members: Copy member names | Comma list; toast "N names copied" | DlgDetails.qml:428 | app.copy |
| S-716 | Members menu: Make or Remove as Channel Manager | Three-dot button on hover or right-click; only for admins and managers; toast | DlgDetails.qml:381, 400 | ws.setManager |
| S-717 | Members menu: Remove from channel | Not in the general channel, not yourself; confirms in the row, "Removing…", toast | DlgDetails.qml:389, 413 | ws.kick |
| S-718 | Members: Add people row | First row, only if you are in a not archived channel; opens the add view | DlgDetails.qml:331 | none |
| S-719 | Add people: picker | Chips with photo, list max 60 without bots or members; Enter picks, Enter on empty or Ctrl+Enter adds, Backspace removes the last, Esc clears then goes back; "Everyone is already here" | DlgDetails.qml:437, 1044 | none |
| S-720 | Add people: Add | "Adding…"; toast "N people added to the channel"; error under the list | DlgDetails.qml:471, 1225 | ws.invite |
| S-721 | Settings: Change to a private channel | Public, not general, not archived; confirms in place; cannot be undone; toast | DlgDetails.qml:191, 1268 | ws.convertToPrivate |
| S-722 | Settings: Archive channel for everyone | Not general; confirms in place; toast "Channel archived" | DlgDetails.qml:177, 1269 | ws.setArchived(true) |
| S-723 | Settings: Unarchive channel | Only when archived; no confirmation | DlgDetails.qml:1582 | ws.setArchived(false) |
| S-724 | Settings: Delete this channel | Red panel; the box "Yes, permanently delete the channel" must be checked first; toast "Channel deleted" | DlgDetails.qml:205, 1292 | ws.deleteChannel |
| S-725 | Settings: general channel | Only a text that it cannot be archived, deleted or made private | DlgDetails.qml:1275 | none |

## Dialogs

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-726 | Create a section: name | Placeholder "e.g. Project Unicorn", max 80 characters, counter while focused (red at the limit), round clear button; Enter creates | DlgNewSection.qml:42, SectionField.qml:77 | ws.createSection |
| S-727 | Create a section: emoji | Button in the field opens the emoji picker; right click removes; footer "Remove emoji" when set | SectionField.qml:41, DlgNewSection.qml:78 | win.emojiPicker |
| S-728 | Create a section: states | "Creating…" while busy; empty name: "Give the section a name."; server error in red; text says sections are private to you | DlgNewSection.qml:20 | ws.createSection |
| S-729 | Rename this section | Same field prefilled; Save is enabled only after a change; "Saving…" while busy | DlgRenameSection.qml:6 | ws.renameSection |
| S-730 | Block pick: list | Search field (Enter picks the first), prefix matches first, you first with "(you)", max 200 rows, "No matches" | DlgBlockPick.qml:47, 106 | none |
| S-731 | Block pick: calendar | Previous and next month, weekday letters from Sunday, picked day filled, today outlined | DlgBlockPick.qml:155 | none |
| S-732 | Block pick: time field | Accepts 17:30, 1730, 17h30, 5pm; Done disabled when invalid | DlgBlockPick.qml:75, 211 | none |
| S-733 | Create snippet: Title | Optional; placeholder "snippet.<ext>"; Enter goes to the content | DlgSnippet.qml:60 | none |
| S-734 | Create snippet: Type | "Auto Detect Type" by default; 10 common types and a "More types" submenu | DlgSnippet.qml:32, 73 | U.SNIPPET_TYPES |
| S-735 | Create snippet: Content | Monospace, 220 px, line numbers, Tab inserts 2 spaces; prefilled from the composer | DlgSnippet.qml:105 | none |
| S-736 | Create snippet: Wrap | Check box; hides line numbers | DlgSnippet.qml:153 | none |
| S-737 | Create snippet: message | Optional text "Add a message, if you'd like." | DlgSnippet.qml:170 | none |
| S-738 | Create snippet: send | "Create Snippet" or Ctrl+Enter; disabled when empty; subtitle "Shared in #x" or "Shared in a thread in #x"; clears the composer text | DlgSnippet.qml:41, 179 | ws.sendSnippet |
| S-739 | Add link: Text | Prefilled with the selection; Enter saves or goes to Link | DlgLink.qml:40 | none |
| S-740 | Add link: Link | Adds https:// without a scheme; an email becomes mailto; Save disabled when empty | DlgLink.qml:16, 52 | none |
| S-741 | Dialog frame | Centered card over a dim scrim: title, optional subtitle, cross button ("Close"), content, footer; default 520 px, max window height less 80 px; no open animation | DialogFrame.qml:16, 35 | none |
| S-742 | Dialog dismiss | Esc, the cross or a click on the scrim closes it; the wheel does not pass through | DialogFrame.qml:26, 32 | none |
| S-743 | Dialog initial focus | The main field or button gets the keyboard; else the dialog itself | DialogFrame.qml:27 | none |
| S-744 | Confirm dialog | Title, text, optional quote (max 6 lines), Cancel and confirm; confirm is red if dangerous, else primary; 460 px | DlgConfirm.qml:8, 64 | args.action |
| S-745 | Confirm: message preview | For Delete message the real message (photo, name, long time, body, files, no reactions) in a bordered box, max 320 px, not interactive; 520 px card | DlgConfirm.qml:32 | Model.patch |
| S-746 | Confirm keys | Confirm has the focus: Enter confirms, Esc cancels, Tab and Left or Right move between the buttons | DlgConfirm.qml:76 | none |
| S-747 | About: mark and version | Slack mark 64 px, name, "Version X" from the manifest, text that this is an unofficial client | DlgAbout.qml:38 | app.manifest |
| S-748 | About: update line | Green link "Version X is available · update…", "Updating to X…", "Version X is installed · reload to use it"; click updates | DlgAbout.qml:66 | updater.update |
| S-749 | About: workspace list | Icon or initials, name, domain and state dot: Demo workspace (blue), Session expired (red), Connected · live (green), Connected · reconnecting live updates (yellow), Connecting… (gray); "No workspace signed in yet." | DlgAbout.qml:24, 104 | ws.live, ws.booted, app.expired |
| S-750 | About: buttons | "Keyboard shortcuts" opens the guide; "Close" or Enter closes | DlgAbout.qml:173 | dialog shortcuts |
| S-751 | Browse channels: list | All public channels of the directory plus your private ones, 66 px rows: icon, name, "Joined", member count, description; 760 px card | DlgBrowse.qml:32, 202 | ws.loadDirectory |
| S-752 | Browse channels: search | Accent-insensitive search in name and description, 120 ms delay, a leading # is ignored | DlgBrowse.qml:54, 89 | U.fold |
| S-753 | Browse channels: keys | Up, Down, PageUp and PageDown (8 rows), Enter opens the selected row | DlgBrowse.qml:106 | none |
| S-754 | Browse channels: open | Click or "View" (on hover or selection) opens the channel, as a preview if you are not in it | DlgBrowse.qml:223, 293 | ws.open |
| S-755 | Browse channels: Join | Button on hover for public, not archived channels you are not in; joins and the list stays open | DlgBrowse.qml:299 | ws.join |
| S-756 | Browse channels: Leave | Button on hover for public channels you are in, not the general one | DlgBrowse.qml:307 | ws.leave |
| S-757 | Browse channels: sort A to Z | Default; saved as `browseSort` | DlgBrowse.qml:173 | app.setSetting |
| S-758 | Browse channels: sort Most members | Same menu | DlgBrowse.qml:174 | app.setSetting |
| S-759 | Browse channels: sort Newest | Same menu | DlgBrowse.qml:175 | app.setSetting |
| S-760 | Browse channels: Show archived channels | Toggle, off by default, not saved; the sort button then adds "· with archived" | DlgBrowse.qml:177 | none |
| S-761 | Browse channels: Create channel | Button at the top; also in the empty state of a search | DlgBrowse.qml:114, 334 | dialog newChannel |
| S-762 | Browse channels: count and states | "N channels", "Loading channels…", "No channels match “x”", "No channels here yet" | DlgBrowse.qml:128, 318 | ws.directory |
| S-763 | Browse channels: paging | 240 rows at first, 240 more near the end | DlgBrowse.qml:67 | none |
| S-764 | Create a channel: Name | Changed as typed: lowercase, spaces to hyphens, other characters dropped, max 80, counter of characters left; # or lock icon by visibility; Enter goes to Description | DlgNewChannel.qml:25, 70 | U.normalizeChannel |
| S-765 | Create a channel: Description | Optional, max 250; Enter creates | DlgNewChannel.qml:119 | none |
| S-766 | Create a channel: Visibility | Public (default) or Private, each with a hint | DlgNewChannel.qml:131 | none |
| S-767 | Create a channel: Create | Disabled without a name; "Creating…"; error in red; Ctrl+Enter also creates; started from a section it goes in that section | DlgNewChannel.qml:46, 160 | ws.createChannel |
| S-768 | App approval dialog | "Approve this app for installation?" or "Restrict this app from installation?": icon, name, scopes under "Bot scopes (N)" and "User scopes (N)" with descriptions | DlgAppApproval.qml:25, 144 | ws.fetchAppRequest |
| S-769 | App approval: answer | "Approve" (green) or "Deny" (red), Enter confirms, Tab and arrows move; toast with the result | DlgAppApproval.qml:39, 205 | ws.resolveAppRequest |
| S-770 | App approval: states | "Loading scopes", "No scopes", "This request has already been handled.", errors in a red box; a restriction adds a note on configurations | DlgAppApproval.qml:35, 58, 135, 193 | none |
| S-771 | Forward: To field | One destination as a chip; empty query lists "Recent" then 40 "Conversations"; typing ranks conversations and people without a DM | DlgForward.qml:113, 208 | none |
| S-772 | Forward: keys | Up, Down, PageUp and PageDown (5), Enter or Tab picks, Ctrl+U clears | DlgForward.qml:284 | none |
| S-773 | Forward: note | The full composer in note mode, "Add a message, if you'd like."; Enter sends | DlgForward.qml:399 | RichDoc.toBlocks |
| S-774 | Forward: preview | The message without reactions, max 230 px, with "Posted in #x · <time>" | DlgForward.qml:412 | none |
| S-775 | Forward: Copy link | Toast "Link copied" | DlgForward.qml:498 | ws.permalink |
| S-776 | Forward: Forward | Disabled without destination; Ctrl+Enter; sends the link and the files, opens the destination; toast "Forwarded to x" | DlgForward.qml:187, 506 | ws.forward, ws.openDm |
| S-777 | New message: To field | Up to 8 people as chips; people you talked to lately first; max 60 results; 42 px rows with photo, presence, status, real name, title | DlgNewMessage.qml:107, 190 | none |
| S-778 | New message: channel mode | A leading # lists your channels, then the ones you can join, then opens the one picked | DlgNewMessage.qml:129 | ws.loadDirectory, ws.open |
| S-779 | New message: keys | Up, Down, PageUp and PageDown (6), Enter or Tab adds, Enter on empty or Ctrl+Enter opens, Backspace removes the last chip, Ctrl+U clears | DlgNewMessage.qml:265 | none |
| S-780 | New message: Go | Opens the DM or group DM; "Pick at least one person."; "At most 8 people in a conversation." | DlgNewMessage.qml:150, 169, 441 | ws.openDm |
| S-781 | New message: empty states | "Loading people…", "No channel found", "Everyone is already here", "No one found" | DlgNewMessage.qml:397 | none |
| S-782 | Invite: To | Emails as chips, split by comma, semicolon or space; duplicates dropped; bad ones in red with the reason; placeholder uses your domain | DlgInvite.qml:35, 164 | none |
| S-783 | Invite: Add to channels | Optional chips; 4 suggested pills, search shows 4 of your channels; Enter picks | DlgInvite.qml:91, 284 | none |
| S-784 | Invite: Message | Optional note | DlgInvite.qml:447 | none |
| S-785 | Invite: Send | "Sending…", Ctrl+Enter or Ctrl+S; toast with count; closes when all are sent | DlgInvite.qml:125, 486 | ws.inviteToTeam |
| S-786 | Invite: refused addresses | Stay in the field in red with Slack's reason in words (already in, already invited, invalid, deactivated, domain, limit, permission, admin approval) and can be tried again | DlgInvite.qml:63, 143, 257 | none |
| S-787 | People directory | Photo cards in a grid (min 2 columns), A to Z, without bots or deactivated; name, presence, status emoji, title; click opens the profile; 880 px | DlgPeople.qml:22, 112 | ws.profileUser |
| S-788 | People: search | Name, username or title, all words, 120 ms delay; count "N people"; 240 cards at a time | DlgPeople.qml:35, 45, 69 | U.fold |
| S-789 | People: Message | Button on a card on hover or selection, not on your own | DlgPeople.qml:174 | ws.openDm |
| S-790 | People: keys | Arrows move in the grid, Enter opens the profile, Ctrl+Enter opens the DM | DlgPeople.qml:82 | none |
| S-791 | People: empty state | "No one matches “x”" with "Invite people"; "No one here yet" | DlgPeople.qml:248 | dialog invite |
| S-792 | Edit your profile: Full name | Required, max 80; "Your full name can't be empty." | DlgProfileEdit.qml:46, 78 | none |
| S-793 | Edit your profile: Display name | Max 80 | DlgProfileEdit.qml:90 | none |
| S-794 | Edit your profile: Title | Max 120 | DlgProfileEdit.qml:111 | none |
| S-795 | Edit your profile: time zone | Read-only with the UTC offset | DlgProfileEdit.qml:130 | user.tzLabel |
| S-796 | Edit your profile: photo | System chooser, click or drop; JPG, PNG, GIF; "Keep the current photo" undoes it | DlgProfileEdit.qml:27, 150, 200 | U.filePicker |
| S-797 | Edit your profile: Save changes | Enter or Ctrl+Enter; "Saving…"; toast "Profile updated" | DlgProfileEdit.qml:43, 239 | ws.saveProfile |
| S-798 | Shortcuts guide | Seven groups (Navigation, Messages, Selected message, Formatting, Threads & panels, Workspaces, App) with keycaps, two columns when wide; 980 px | DlgShortcuts.qml:17, 194 | none |
| S-799 | Shortcuts guide: search | Finds keys, texts or groups in both languages; match marked in yellow, keycaps lit; count "N shortcuts"; "No shortcuts match" | DlgShortcuts.qml:100, 128, 183 | U.fold |
| S-800 | Shortcuts guide: keys | Esc clears then closes, Ctrl+U clears, Up and Down flick, PageUp and PageDown page | DlgShortcuts.qml:152 | none |

## Preferences

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-801 | Preferences dialog | 860 px, six sections at the left: Notifications, Sidebar, Messages & media, Language, Accessibility, Advanced; Up, Down, Tab change the section; each change applies at once | DlgPreferences.qml:10, 28 | app.setSetting |
| S-802 | Show desktop notifications | On by default; same setting as the bar icon | DlgPreferences.qml:145 | app.setNotifySetting(notifications) |
| S-803 | Notification sound | None, Glass chime, Synth pluck, Kalimba tap, Crystal ping, Mention, Droplet, Vibraphone, Wood blocks, Retro blip, Paper chime; default Glass chime; a pick plays it; `notifySound`; dimmed to 45% when notifications are off | DlgPreferences.qml:167 | app.playSound |
| S-804 | Notification sound: play button | Plays each sound without picking it | DlgPreferences.qml:171, 187 | app.playSound |
| S-805 | Show message preview | On by default; off shows only who and where | DlgPreferences.qml:190 | app.setNotifySetting(notificationPreview) |
| S-806 | Pause notifications per workspace | "Not paused" or "Paused until …" with "Pause…" (30 minutes, 1 hour, 2 hours, Until tomorrow, Until next week, Custom…) or "Resume" | DlgPreferences.qml:42, 214 | ws.pause, ws.resume |
| S-807 | Notify me about | Shows each workspace's level: All new messages; Direct messages, mentions and keywords; Only VIPs; Nothing; "Change on Slack" opens the browser | DlgPreferences.qml:35, 259 | ws.globalNotify |
| S-808 | Show profile photos | Photos and not presence dots in the sidebar; default follows Slack's own preference; `sidebarAvatars` | DlgPreferences.qml:296 | app.setSetting |
| S-809 | Bar beside unread conversations | On by default; `unreadBar` | DlgPreferences.qml:305 | app.setSetting |
| S-810 | Tint unread conversations | Off by default; `unreadBackground` | DlgPreferences.qml:313 | app.setSetting |
| S-811 | Workspaces in the sidebar | Stacked (default) or Expanded; `railWorkspaces` | DlgPreferences.qml:334 | app.setSetting |
| S-812 | Clock | 24-hour or 12-hour with a sample; default 24-hour; `clock` | DlgPreferences.qml:354 | app.setSetting |
| S-813 | Message spacing | Comfortable (default) or Compact; `spacing` | DlgPreferences.qml:366 | app.setSetting |
| S-814 | Emoji style | Slack's emoji (default) or System emoji, with 8 samples; `emojiStyle` | DlgPreferences.qml:378 | app.setSetting |
| S-815 | Show the formatting toolbar | On by default; `composerToolbar` | DlgPreferences.qml:398 | app.setSetting |
| S-816 | Load images from link previews | On by default; `previewImages`; Slack's own pictures always load | DlgPreferences.qml:411 | app.setSetting |
| S-817 | Language | English (US) or Português (Brasil), live; default from the system LANG; `lang` | DlgPreferences.qml:438 | app.setSetting |
| S-818 | Zoom slider | 70% to 160% in steps of 10%, minus and plus buttons, applied on release; `zoom` | DlgPreferences.qml:458, 475 | app.setSetting |
| S-819 | Zoom: Reset to 100% | Disabled at 100% | DlgPreferences.qml:518 | app.setSetting |
| S-820 | Advanced: workspace cards | Icon, name, "current" tag, domain, handle, Ctrl+N shortcut | DlgPreferences.qml:552 | app.workspaces |
| S-821 | Advanced: Notification preferences on slack.com | Opens the browser | DlgPreferences.qml:628 | none |
| S-822 | Advanced: Sign out | Per workspace, with confirmation | DlgPreferences.qml:55, 629 | app.signOut |
| S-823 | Advanced: Add a workspace | Opens the dialog | DlgPreferences.qml:633 | dialog addWorkspace |
| S-824 | Advanced: Settings and sessions folder | Path and "Open" | DlgPreferences.qml:648 | app.configDir |
| S-825 | Advanced: Cache folder | Path and "Open" | DlgPreferences.qml:649 | app.cacheDir |
| S-826 | Advanced: Check for updates | On by default; after start and every six hours; `checkUpdates` | DlgPreferences.qml:674 | app.setSetting |

## Status, pause and presence

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-827 | Pause menu: Resume notifications | Only while paused, under a header "Paused until <time>"; toast "Notifications resumed" with the workspace name if there are several | Rail.qml:343 | ws.resume |
| S-828 | Pause menu: 30 minutes | Pauses this workspace; toast "Notifications paused until <time>" | Rail.qml:349 | ws.pause(30) |
| S-829 | Pause menu: 1 hour | Same, 60 minutes | Rail.qml:350 | ws.pause(60) |
| S-830 | Pause menu: 2 hours | Same, 120 minutes | Rail.qml:351 | ws.pause(120) |
| S-831 | Pause menu: Until tomorrow | Until 9:00 tomorrow; hint shows the time | Rail.qml:352 | ws.pause, U.minutesUntilTomorrow9 |
| S-832 | Pause menu: Until next week | Until Monday 9:00; hint "Mon <time>" | Rail.qml:353 | ws.pause, U.minutesUntilNextWeek9 |
| S-833 | Pause menu: Custom… | Opens the pause dialog | Rail.qml:355 | dialog pause |
| S-834 | Pause menu: Notification preferences | Opens Preferences on Notifications | Rail.qml:357 | dialog preferences |
| S-835 | Presence dot: active | Filled green; in a selected row it takes the row's text color | PresenceDot.qml:61 | ws.isActive |
| S-836 | Presence dot: away | Hollow ring in dim color, contrast-corrected against the background | PresenceDot.qml:26, 61 | ws.isActive |
| S-837 | Presence dot: paused | A small "z" at the top right: open ring (290 degrees) when away, a bite out of the dot when active | PresenceDot.qml:71, 91, 116 | ws.isPaused |
| S-838 | Presence dot cut-out | A ring of the background color separates the dot from the photo and follows the row's hover or selected color | PresenceDot.qml:43, SidebarRow.qml:39 | none |
| S-839 | Status tooltip | Bubble over a status emoji: emoji, bold status (max 260 px, wraps) and when it clears; 400 ms delay | StatusTip.qml:11 | U.statusUntil |
| S-840 | Profile menu | 300 px card at the bottom left beside the rail (or at the pointer): photo (click opens the profile), name, presence dot, "Active" or "Away" | DlgAccount.qml:180, 198 | ws.isActive |
| S-841 | Profile menu: keys | Up, Down, Tab wrap; Enter or Space acts; Right opens the pause submenu, Left closes it; Esc closes the submenu, then the menu; Backspace or Delete on the status clears it | DlgAccount.qml:150 | none |
| S-842 | Profile menu: status field | Status emoji, text and "Until …", or "Update your status"; click opens the status dialog | DlgAccount.qml:266 | dialog status |
| S-843 | Profile menu: Clear status | Cross in the field, only with a status | DlgAccount.qml:337 | ws.setStatus("") |
| S-844 | Profile menu: Set yourself as away / active | Label follows the present state; toast | DlgAccount.qml:51 | ws.setAway |
| S-845 | Profile menu: Pause notifications | Opens a submenu on hover, click or Right; while paused it says "Notifications paused" and until when, in yellow | DlgAccount.qml:53 | ws.dnd |
| S-846 | Pause submenu: Resume notifications | Only while paused, under "Paused until …"; toast "Notifications resumed" with the workspace name | DlgAccount.qml:80, 108 | ws.resume |
| S-847 | Pause submenu: 30 minutes | Toast "Notifications paused until …" (same for all items below) | DlgAccount.qml:86, 101 | ws.pause(30) |
| S-848 | Pause submenu: 1 hour | Item | DlgAccount.qml:87 | ws.pause(60) |
| S-849 | Pause submenu: 2 hours | Item | DlgAccount.qml:88 | ws.pause(120) |
| S-850 | Pause submenu: Until tomorrow | 9:00, hour shown as hint | DlgAccount.qml:89 | ws.pause |
| S-851 | Pause submenu: Until next week | Monday 9:00, shown as hint | DlgAccount.qml:91 | ws.pause |
| S-852 | Pause submenu: Custom… | Opens the pause dialog | DlgAccount.qml:93 | dialog pause |
| S-853 | Pause submenu: Notification preferences | Opens Preferences on Notifications | DlgAccount.qml:95 | dialog preferences |
| S-854 | Profile menu: Profile | Opens your profile pane | DlgAccount.qml:56 | ws.profileUser |
| S-855 | Profile menu: Preferences | Hint Ctrl+, | DlgAccount.qml:57 | dialog preferences |
| S-856 | Profile menu: Keyboard shortcuts | Hint Ctrl+/ | DlgAccount.qml:58 | dialog shortcuts |
| S-857 | Profile menu: Check for updates | The menu stays open; "Checking for updates…"; "Reload to update" once updated | DlgAccount.qml:60 | updater.check |
| S-858 | Profile menu: Update to X… | Green; only when there is one; "Updating…" while it runs; manual instructions if the copy is not in git | DlgAccount.qml:67 | updater.update |
| S-859 | Profile menu: About Slack | Adds "· update available" when so | DlgAccount.qml:72 | dialog about |
| S-860 | Profile menu: Sign out of <workspace> | Red; confirmation that drafts and cache are deleted and the browser stays signed in | DlgAccount.qml:75, 114 | app.signOut |
| S-861 | Pause dialog: day | Seven day tiles per page ("Today", "Tomorrow", weekday), arrows for previous and next week; 560 px | DlgPause.qml:102 | none |
| S-862 | Pause dialog: time | 48 half-hour slots in 6 columns; past slots at 35% and disabled; starts at the next half hour | DlgPause.qml:44, 182 | none |
| S-863 | Pause dialog: keys | Left and Right change the day, Up and Down one slot, PageUp and PageDown six slots, Enter saves | DlgPause.qml:75 | none |
| S-864 | Pause dialog: summary | Yellow box "Notifications paused until … · for 3 h"; red "Pick a date and time in the future."; updated every 30 s | DlgPause.qml:23, 237 | U.untilLabel |
| S-865 | Pause dialog: Pause | Applies to one workspace (subtitle "Only in X." with several); toast | DlgPause.qml:11, 66 | ws.pause |
| S-866 | Set a status: emoji | Button opens the picker; right-click removes it | DlgStatus.qml:158, 191 | win.emojiPicker |
| S-867 | Set a status: text | Max 100, counter from 80, Ctrl+U clears, Enter saves; prefilled with the current status | DlgStatus.qml:126, 175 | none |
| S-868 | Set a status: Clear button in field | Empties emoji, text and expiry | DlgStatus.qml:234 | none |
| S-869 | Set a status: suggestions | In a meeting (1 hour), Commuting (30 minutes), Out sick (Today), Vacationing (Don't clear), Working remotely (Today) | DlgStatus.qml:31, 368 | none |
| S-870 | Set a status: Clear after | Keep the current expiry, Don't clear, 30 minutes, 1 hour, 4 hours, Today, This week, Choose date and time… | DlgStatus.qml:38, 152 | none |
| S-871 | Set a status: own date and time | Day menu of 14 days and a time field (17:30, 1730, 17h30, 5pm); Up and Down change 15 minutes; "Not a valid time", "Pick a time in the future" | DlgStatus.qml:81, 109, 293 | none |
| S-872 | Set a status: Clear status | Only with a status set | DlgStatus.qml:151, 418 | ws.setStatus("") |
| S-873 | Set a status: Save | Or Ctrl+Enter; empty emoji and text clears the status; disabled while the custom time is invalid | DlgStatus.qml:143, 430 | ws.setStatus |
| S-874 | Toast: presence | "You're set to away" or "You're set to active" | core/Workspace.qml:3459 | ws.setAway |

## Shortcuts

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-875 | Ctrl+K, Ctrl+T, Ctrl+G | Open search | Shortcuts.qml:18 | win.search |
| S-876 | Ctrl+Shift+K | Toggle DMs tab | Shortcuts.qml:19 | win.railTab |
| S-877 | Ctrl+Shift+M | Toggle Activity tab | Shortcuts.qml:20 | win.railTab |
| S-878 | Ctrl+Shift+S | Toggle Later tab | Shortcuts.qml:21 | win.railTab |
| S-879 | Ctrl+Shift+T | Threads view on Home | Shortcuts.qml:22 | ws.showView("threads") |
| S-880 | Alt+Up | Previous conversation in the sidebar | Shortcuts.qml:23 | ws.step |
| S-881 | Alt+Down | Next conversation | Shortcuts.qml:24 | ws.step |
| S-882 | Alt+Shift+Up, Ctrl+Shift+A | Previous unread conversation | Shortcuts.qml:25 | ws.step(unread) |
| S-883 | Alt+Shift+Down | Next unread conversation | Shortcuts.qml:26 | ws.step(unread) |
| S-884 | Alt+Left, Ctrl+[ | Back in history | Shortcuts.qml:27 | ws.goBack |
| S-885 | Alt+Right, Ctrl+] | Forward in history | Shortcuts.qml:28 | ws.goForward |
| S-886 | Shift+Esc | Mark all as read | Shortcuts.qml:29 | ws.markAllRead |
| S-887 | Ctrl+N | New message | Shortcuts.qml:30 | dialog newMessage |
| S-888 | Ctrl+Shift+L | Browse channels | Shortcuts.qml:31 | dialog browse |
| S-889 | Ctrl+, | Preferences | Shortcuts.qml:32 | dialog preferences |
| S-890 | Ctrl+/, F1 | Toggle the shortcuts dialog | Shortcuts.qml:33 | dialog shortcuts |
| S-891 | Ctrl+Shift+Y | Set a status | Shortcuts.qml:34 | dialog status |
| S-892 | Ctrl+P | Toggle the account card | Shortcuts.qml:35 | dialog account |
| S-893 | Ctrl+. | Close the thread or profile pane | Shortcuts.qml:36 | ws.thread, ws.profileUser |
| S-894 | Ctrl+Shift+I, Alt+I | DM: profile pane; otherwise conversation details | Shortcuts.qml:37 | dialog details |
| S-895 | Ctrl+Tab, Ctrl+PgDown | Next workspace | Shortcuts.qml:38, 40 | app.switchBy(1) |
| S-896 | Ctrl+Shift+Tab, Ctrl+PgUp | Previous workspace | Shortcuts.qml:39, 41 | app.switchBy(-1) |
| S-897 | Ctrl+1 to Ctrl+9 | Switch to workspace N | Shortcuts.qml:42 | app.switchTo |
| S-898 | Ctrl+=, Ctrl++ | Zoom in by 10%, maximum 160%; toast with the percentage | Shortcuts.qml:49, 12 | app.setSetting(zoom) |
| S-899 | Ctrl+- | Zoom out by 10%, minimum 70% | Shortcuts.qml:50 | app.setSetting(zoom) |
| S-900 | Ctrl+0 | Zoom 100% | Shortcuts.qml:51 | app.setSetting(zoom) |
| S-901 | Ctrl+Shift+\ | Emoji picker to react to the last message of the open conversation | Shortcuts.qml:52 | ws.react |
| S-902 | Ctrl+R | Reload the workspace and directory; toast "Reloading…" | Shortcuts.qml:62 | ws.start, ws.loadDirectory |
| S-903 | Ctrl+W, Ctrl+Q | Close the window | Shortcuts.qml:63 | app.hideWindow |
| S-904 | Message key E | Edit the selected message (own only) | MessageItem.qml:611 | ws.editing |
| S-905 | Message key Delete or Backspace | Delete with confirmation (own only) | MessageItem.qml:612 | win.confirmDelete |
| S-906 | Message key R | Emoji picker for a reaction | MessageItem.qml:614 | ws.react |
| S-907 | Message key T or Enter | Open the thread; inside a thread it goes to the reply box | MessageItem.qml:615, MessageList.qml:383 | ws.openThread |
| S-908 | Message key A | Save for later toggle | MessageItem.qml:618 | ws.toggleSaved |
| S-909 | Message key P | Pin toggle | MessageItem.qml:619 | ws.togglePin |
| S-910 | Message key S or F | Forward | MessageItem.qml:620 | dialog forward |
| S-911 | Message key U | Mark unread | MessageItem.qml:622 | ws.markUnread |
| S-912 | Message key M | Menu "Remind me about this" with the five times | MessageItem.qml:623 | ws.remind |
| S-913 | Message key L | Copy link | MessageItem.qml:629 | ws.permalink |
| S-914 | Message keys on a tombstone | Only R, T, Enter and L act | MessageItem.qml:608 | none |

## Notifications

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-915 | One per message | One desktop notification for each message that notifies in Slack; a message heard twice notifies once (last 200 keys) | Service.qml:1011, 1019 | ws.notify, app.firstNotice |
| S-916 | Title of a message notification | Sender name, plus " · #channel" or group name outside a DM, " (thread)" for thread replies, and " · workspace" with more than one workspace | Service.qml:1045 | app.notifyFrom |
| S-917 | Body of a message notification | Message as limited HTML (bold, italic, strike) or "New message" when preview is off or empty | Service.qml:1047 | Bar.notificationHtml |
| S-918 | Reaction notification | Title is the reactor; body "reacted <emoji> to your message" plus ": <message>" if preview is on. Custom emoji shows as `:name:` | Service.qml:1027 | app.notifyFrom |
| S-919 | Notification photo | Sender photo from the cache, downloaded with a 4 s limit; Slack mark if missing | Service.qml:1064 | app.sendNotification |
| S-920 | Notification click | Opens the conversation at that message, or the thread at that reply; works after a shell restart because it runs an IPC command | Service.qml:1051 | IPC openAt, openThread |
| S-921 | Notification sound throttle | The sound plays at most once per 1500 ms | Service.qml:1054 | app.playSound |
| S-922 | Sound fallback | If the bundled file is missing, plays the freedesktop message sound | Service.qml:102 | app.playSound |
| S-923 | Sound setting migration | Unset `notifySound` follows the old `sound` switch: off is "none", on is "glass-chime" | Service.qml:95 | app.notifySound |
| S-924 | Notifications off in read-only mode | No notifications with SLACKQS_READONLY=1 | Service.qml:1020 | app.notifyFrom |
| S-925 | Shared notify settings | `notifications` and message preview are the bar widget's settings when it is on the bar; a switch in Preferences writes both places | Service.qml:87, 110 | app.setNotifySetting |

## Bar widget

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-926 | Setting `iconStyle` | Default Outline: white mark with a dark blurred edge. Also Color (Slack colors), Mono (tinted like text), Glyph (any Nerd Font character) | Widget.qml:22, 423; manifest.json:62 | none |
| S-927 | Setting `glyph` | Default "󰒱"; used by the Glyph style, centered by its ink | Widget.qml:23, 488; manifest.json:75 | none |
| S-928 | Setting `glyphSize` | 0 to 32 px, default 0 (the bar's icon size, min 8) | Widget.qml:24, 453; manifest.json:82 | none |
| S-929 | Setting `glyphOffsetY` | -6 to 6 px, step 0.5, default 0 | Widget.qml:25; manifest.json:92 | none |
| S-930 | Setting `badge` | Count (default), Dot, None | Widget.qml:26, 459, 616; manifest.json:102 | none |
| S-931 | Setting `badgeLayout` | Split (default): DM badge bottom right, channel badge top right. Combined: one badge bottom right, DM color if a DM waits, else channel color | Widget.qml:33, 471, 652; manifest.json:114 | none |
| S-932 | Setting `dmColor` | Default #b65f4e; empty uses the theme's urgent color | Widget.qml:34, 71; manifest.json:125 | none |
| S-933 | Setting `channelColor` | Default #467996; empty uses the DM color | Widget.qml:35, 72; manifest.json:132 | none |
| S-934 | Setting `channelBadge` | Unread (default): mentions plus unread channels that notify you. Mentions: mentions only. All unread: every unread channel. None. Old true and false values still work | Widget.qml:29, 465; lib/Bar.js:181; manifest.json:139 | Bar.channelBadgeCount |
| S-935 | Setting `badgeScale` | Dot size as a share of the icon: 0.2 to 0.9, step 0.05, default 0.45 | Widget.qml:36, 622; manifest.json:152 | none |
| S-936 | Setting `tintWhenUnread` | Default off. Mono and Glyph icons take the DM or channel color while something waits; the glyph fades color in 160 ms | Widget.qml:37, 451, 504; manifest.json:162 | none |
| S-937 | Setting `hideMode` | What a click on the open window does: Special workspace (default) hides it there; Never hide only focuses it | Widget.qml:38, 105; manifest.json:169 | app.toggleWindow |
| S-938 | Setting `specialWorkspace` | Name of the special workspace, default "scratchpad" | Widget.qml:39, 105; manifest.json:180 | app.barOptions |
| S-939 | Setting `openInSpecial` | Default off. The window opens straight in the special workspace | Widget.qml:40, 105; manifest.json:187 | app.barOptions |
| S-940 | Setting `autoStart` | Default off. The window opens 2.5 s after the shell starts, once per shell, from the first monitor's widget only | Widget.qml:41, 335; manifest.json:194 | app.launchWindow |
| S-941 | Setting `launchForeground` | Default on. A new window is shown and focused; off opens it in the background | Widget.qml:42, 343; manifest.json:201 | app.launchWindow |
| S-942 | Setting `dimWhenClosed` | Default on. The icon is dimmed while the window is closed or signed out | Widget.qml:43, 428; manifest.json:208 | none |
| S-943 | Setting `hideWhenNotRunning` | Default off. The icon leaves the bar while signed out | Widget.qml:44, 397; manifest.json:214 | none |
| S-944 | Setting `middleClickCloses` | Default on. Middle click closes the window; counts and notifications go on | Widget.qml:45, 431; manifest.json:220 | app.hideWindow |
| S-945 | Setting `hoverPreview` | Default on. Hover opens the card; off shows only a tooltip (the signed-out card still opens) | Widget.qml:46, 366; manifest.json:226 | none |
| S-946 | Setting `previewRows` | Rows per card section, 1 to 20, default 6 | Widget.qml:47, 162; manifest.json:232 | Bar.previewRows |
| S-947 | Setting `previewMessages` | Unread messages per row, 1 to 5, default 3 | Widget.qml:48, 162; manifest.json:241 | Bar.previewRows |
| S-948 | Setting `previewChannels` | Default off. On lists every unread channel, also muted and mentions-only ones | Widget.qml:49; lib/Bar.js:449; manifest.json:251 | Bar.eligible |
| S-949 | Setting `channelMentionsOnly` | Default off. On: a channel without a mention gives no badge and no row, only the footer count | Widget.qml:56; lib/Bar.js:151; manifest.json:258 | Bar.totals |
| S-950 | Setting `showReactions` | Default on. Reactions section in the card and floating emoji; reactions never count in a badge | Widget.qml:50, 165, 189; manifest.json:265 | Bar.reactionRows |
| S-951 | Setting `showThreads` | Default on. Threads you follow count in the badges and have a section in the card | Widget.qml:53, 168, 462; manifest.json:272 | Bar.threadRows |
| S-952 | Setting `notifications` | Default on. Desktop notifications; if unset, the app's own switch counts | Widget.qml:59; manifest.json:279 | app.setNotifySetting |
| S-953 | Setting `notificationText` | Default on. Message text in notifications; if unset, the app's `notificationPreview` counts | Widget.qml:61; manifest.json:286 | app.setNotifySetting |
| S-954 | Setting `mutedIndicator` | While you paused every workspace: Bell (default, mark at 45% with a bell-off in the corner), Dim (dimmed icon) or None | Widget.qml:63, 428, 455, 667; manifest.json:293 | none |
| S-955 | Left click | Opens the window, brings it back, or puts it away; signed out it opens the sign-in | Widget.qml:197, 435 | app.toggleWindow |
| S-956 | Right click | Opens or closes the bar menu | Widget.qml:433 | none |
| S-957 | DM badge number | Unread messages in DMs and group DMs, plus thread replies that mention you | Widget.qml:463; lib/Bar.js:168 | Bar.directMessages, Bar.threadMentions |
| S-958 | Channel badge number | By `channelBadge`, plus followed-thread replies without a mention (not under Mentions or None) | Widget.qml:465; lib/Bar.js:536 | Bar.threadBadgeCount |
| S-959 | Badge limit | More than 99 shows "99+" | lib/Bar.js:306 | Bar.badgeLabel |
| S-960 | Badge digits | White digits centered by their ink, not their advance width | Widget.qml:595 | none |
| S-961 | Conversation in front counts as read | The conversation open in the focused window adds nothing to badges or rows | lib/Bar.js:83 | Bar.snapshot |
| S-962 | Conversations left out | Archived ones, those you only view, and DMs with deactivated people | lib/Bar.js:86 | Bar.snapshot |
| S-963 | Before the notification preferences load | Channels stay quiet until then, so no badge shows too much | lib/Bar.js:96 | Bar.snapshot |
| S-964 | Pause and badges | All workspaces paused by you: no badges. Only some: the badges count the others. Slack's scheduled DND does not stop the badges | Widget.qml:151, 154, 459; lib/Bar.js:193 | Bar.unsnoozed |
| S-965 | Tooltip | "Slack", "Slack: N waiting", "(notifications paused)", ", hidden", or "Slack: click to sign in"; only when the card is not available | Widget.qml:408, 429 | none |
| S-966 | Floating reaction | A new reaction to your message rises out of the icon, away from the bar's edge: move and scale 0.8 to 1.35 in 1400 ms OutCubic, fade 1400 ms InQuad | Widget.qml:184, 759, 842 | Bar.newReactions |
| S-967 | Floating reactions: batch | At most 5, oldest first, 220 ms apart; not on first load, nor for a paused workspace | Widget.qml:191, 755; lib/Bar.js:624 | Bar.newReactions |
| S-968 | Floating reactions: slow picture | Waits for the image up to 2500 ms, then flies as the character or `:name:` | Widget.qml:815, 836 | none |
| S-969 | Floating reactions: no input | The popup is transparent and takes no clicks | Widget.qml:777 | none |
| S-970 | Bar on each edge | Top, bottom, left and right bars are supported | Widget.qml:762 | none |
| S-971 | One widget per monitor | Each monitor has its own copy; if one goes, another copy takes over the app's options | Widget.qml:117, 327 | app.barWidget |
| S-972 | Clock tick | Relative times and pause ends are updated every 20 s | Widget.qml:138 | none |

## Bar hover card

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-973 | Open and close delay | Opens after 350 ms of hover, closes 250 ms after the pointer leaves icon and card; not while the menu is open | Widget.qml:366, 382, 389 | none |
| S-974 | Card header | Slack mark, workspace name, "· N waiting", and "· connecting…" while a socket is down | Widget.qml:1059 | Bar.attention |
| S-975 | Pause line | One per paused workspace: "Notifications paused until 14:30" or "Do not disturb until …" | Widget.qml:1095, 401 | Bar.clockLabel |
| S-976 | Pause line: Resume | Click ends the pause of that workspace | Widget.qml:1117 | ws.resume |
| S-977 | Conversation rows | DMs, group DMs, channels that mention or notify you, by latest activity; glyph by kind in DM or channel color | Widget.qml:1155; lib/Bar.js:460 | Bar.previewRows |
| S-978 | Conversation row: marker | Mention count pill, or a dot for a plain unread | Widget.qml:1207 | none |
| S-979 | Conversation row: time | "now", "5m", "3h", "2d"; "<workspace> · " first with more than one workspace | Widget.qml:1239; lib/Bar.js:296 | Bar.relativeTime |
| S-980 | Conversation row: messages | Newest unread messages, oldest first, two lines each, with bold, italic, strike and inline emoji (GIFs move) | Widget.qml:1252 | Bar.messageTokens |
| S-981 | Conversation row: author | Shown only when it changes, never in a DM with that person | lib/Bar.js:480 | none |
| S-982 | Unread preview fetch | While the card is open the unread messages of the listed conversations are fetched, again when a newer one comes | Widget.qml:173 | ws.fetchUnreadPreview |
| S-983 | Row click | Closes the card and opens the conversation at that message, or its thread | Widget.qml:202, 980 | app.openConversation |
| S-984 | Row middle click | Marks the conversation or thread read | Widget.qml:219, 983 | ws.markRead, ws.markThread |
| S-985 | Row mark-read animation | Marker becomes a check over a 20% tint (180 ms OutBack), pause 110 ms, slides 40 px right and fades (190 ms InCubic), folds up (150 ms InOutQuad) | Widget.qml:965 | none |
| S-986 | Row mark-read timing | The read is sent after 640 ms even if the card closed; a thread that did not take comes back after 4 s | Widget.qml:248, 255 | ws.markRead, ws.markThread |
| S-987 | Row hover | 8% tint of the text color | Widget.qml:956 | none |
| S-988 | Hidden rows | "+N more" below the conversations | Widget.qml:1288 | none |
| S-989 | Threads section | Header "Threads": place, count pill (DM color if you are mentioned), time, first message in one line, new replies in two lines each | Widget.qml:1300; lib/Bar.js:545 | Bar.threadRows |
| S-990 | Threads: hidden rows | "+N more threads" | Widget.qml:1454 | none |
| S-991 | Quiet channels footer | "+N muted or mentions-only channels unread", or "+N channels with unread messages, no mentions" | Widget.qml:1466 | Bar.totals |
| S-992 | Reactions section | "Ana reacted 🎉 to your message", with place, message text and time; from the last 24 h, newest first | Widget.qml:1482; lib/Bar.js:131, 640 | Bar.reactionRows |
| S-993 | Reaction row click | Opens the message | Widget.qml:1601 | app.openConversation |
| S-994 | Reactions: hidden rows | "+N more reactions" | Widget.qml:1611 | none |
| S-995 | Card empty states | "No unread messages", "No unread conversations" (threads wait), "Nothing that notifies you", "No unread DMs or mentions" | Widget.qml:1142 | none |
| S-996 | Card signed out | "Not signed in", a help line and a "Sign in" link | Widget.qml:1005 | app.showWindow |

## Bar menu

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-997 | Bar menu: Sign in to Slack… | The only item while signed out | Widget.qml:1779 | app.showWindow |
| S-998 | Bar menu: Open / Show / Hide / Focus Slack | Label by window state: closed, parked, focused (only when `hideMode` is Special workspace), else Focus | Widget.qml:1793 | app.toggleWindow |
| S-999 | Bar menu: Launch on Login | Check; writes `autoStart` | Widget.qml:1808 | writeSetting |
| S-1000 | Bar menu: Launch in Foreground | Check; writes `launchForeground` | Widget.qml:1818 | writeSetting |
| S-1001 | Bar menu: Open in Scratchpad | Check; writes `openInSpecial` | Widget.qml:1828 | writeSetting |
| S-1002 | Bar menu: Group notifications | Check; writes `badgeLayout` Combined or Split | Widget.qml:1838 | writeSetting |
| S-1003 | Bar menu: Channel mentions only | Check; writes `channelMentionsOnly` | Widget.qml:1848 | writeSetting |
| S-1004 | Bar menu: Show threads | Check; writes `showThreads` | Widget.qml:1858 | writeSetting |
| S-1005 | Bar menu: Show reactions | Check; writes `showReactions` | Widget.qml:1868 | writeSetting |
| S-1006 | Bar menu: Desktop notifications | Check; writes the bar's and the app's setting | Widget.qml:1879 | app.setNotifySetting |
| S-1007 | Bar menu: Resume notifications | One per paused workspace, with its name if there are several | Widget.qml:1892 | ws.resume |
| S-1008 | Bar menu: pause workspace stepper | ‹ workspace ›, with several workspaces; starts on the one on screen; wheel steps too | Widget.qml:1912, 267 | none |
| S-1009 | Bar menu: pause 30 minutes | Item | Widget.qml:1922 | ws.pause |
| S-1010 | Bar menu: pause 1 hour | Item | Widget.qml:1923 | ws.pause |
| S-1011 | Bar menu: pause 2 hours | Item | Widget.qml:1924 | ws.pause |
| S-1012 | Bar menu: pause until tomorrow | Until 08:00; before 04:00 it means the coming morning | Widget.qml:1925; lib/Bar.js:283 | ws.pause |
| S-1013 | Bar menu: Until a date and time… | Opens the picker in the menu; starts at the full hour after the next one | Widget.qml:1940; lib/Bar.js:268 | Bar.pickerDefault |
| S-1014 | Pause picker: day | Today up to 30 days ahead; chevrons or wheel | Widget.qml:1956, 300 | Bar.pickerDayLabel |
| S-1015 | Pause picker: hour | 0 to 23, wraps | Widget.qml:1969, 303 | none |
| S-1016 | Pause picker: minute | Steps of 15, wraps | Widget.qml:1983, 304 | none |
| S-1017 | Pause picker: confirm | "Pause until <time>"; disabled with "Pick a time in the future" for a past time | Widget.qml:1990, 309 | ws.pause |
| S-1018 | Bar menu: Set yourself as away / active | Applies to every workspace; the label follows the one on screen | Widget.qml:2003 | ws.setAway |
| S-1019 | Bar menu: Set a status… | Opens the dialog in the window | Widget.qml:2013 | app.openDialog(status) |
| S-1020 | Bar menu: Mark all as read | In every workspace | Widget.qml:2021 | ws.markAllRead |
| S-1021 | Bar menu: Preferences… | Opens the dialog in the window | Widget.qml:2029 | app.openDialog(preferences) |
| S-1022 | Bar menu: Close Slack | Disabled when the window is closed; counts and notifications go on | Widget.qml:2039 | app.hideWindow |

## Links and IPC

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1023 | IPC toggle | Shows the window or puts it away | Service.qml:1281 | app.toggleWindow |
| S-1024 | IPC show | Shows the window | Service.qml:1282 | app.showWindow |
| S-1025 | IPC hide | Closes the window | Service.qml:1283 | app.hideWindow |
| S-1026 | IPC open url | Slack permalink opens in the app ("ok"); other links open in the browser ("browser") or return "unhandled" | Service.qml:1284 | app.tryOpenSlackLink, app.openInBrowser |
| S-1027 | IPC openLink url | Same as open but never uses the browser; returns "unhandled" | Service.qml:1288 | app.tryOpenSlackLink |
| S-1028 | IPC openAt | Switches workspace, shows the window, opens the conversation at a message | Service.qml:1292 | app.openConversation |
| S-1029 | IPC openThread | Same, and opens the thread at a reply | Service.qml:1293 | app.openConversation |
| S-1030 | IPC pause minutes | Pauses notifications in every workspace | Service.qml:1294 | app.pauseAll |
| S-1031 | IPC resume | Resumes each paused workspace | Service.qml:1295 | app.resumeAll |
| S-1032 | IPC status | JSON with signedIn, attention, paused and workspaces (id, name, live, booted) | Service.qml:1304 | app.attention |
| S-1033 | IPC demoEvent | Demo mode only: plays a "reaction" or "message" event; otherwise returns "demo mode only" | Service.qml:1299 | ws.playDemo |
| S-1034 | Slack links open in the app | A permalink to any signed-in workspace (by team id or domain) switches to it and opens the message, thread, or a DM for a user link | Service.qml:1191, 1210 | app.tryOpenSlackLink |
| S-1035 | Allowed external links | Only http, https and mailto open. Others are refused with a log line | Service.qml:1224 | app.openInBrowser |
| S-1036 | Browser choice | Uses `omarchy-launch-browser`, else `xdg-open` | Service.qml:1229 | app.openInBrowser |
| S-1037 | Copy to clipboard | Through `wl-copy` | Service.qml:1187 | app.copy |

## Updater

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1038 | Background check | 20 s after start, then every 6 h: compares the version with the manifest on GitHub's main branch; quiet on error | core/Updater.qml:131, 135 | updater.check |
| S-1039 | Preference checkUpdates | Default on; off stops the background checks, not the manual one | core/Updater.qml:130 | app.setting |
| S-1040 | Manual check | From the account menu; toasts "Slack X is available", "Slack is up to date (X)", "Couldn't check for updates: …" | core/Updater.qml:135, 140 | updater.check |
| S-1041 | Update click | Runs in the background with no terminal; "Updating to X… the shell restarts once it's done" | core/Updater.qml:169; lib/update.sh:70 | updater.update |
| S-1042 | Update by install type | Omarchy plugin: `omarchy plugin update --yes`; own checkout: `git pull --ff-only`; not from git: toast with the address | core/Updater.qml:65, 97; lib/update.sh:200 | updater.update |
| S-1043 | After the update | The shell restarts, the window comes back if it was open, then "Updated to X" | core/Updater.qml:243, 287 | app.showWindow |
| S-1044 | Update not loaded | "Updated to X · click reload to use it"; the button then restarts the shell | core/Updater.qml:202, 266 | updater.reload |
| S-1045 | Update failed | "Didn't update: <first error>", "Couldn't start the update" or "Didn't update: it stopped before the end"; the button comes back | core/Updater.qml:189, 236, 271 | none |
| S-1046 | Update already latest | "Slack is already the latest" | core/Updater.qml:258 | none |
| S-1047 | Update message place | Toast in the open window, else a desktop notification | core/Updater.qml:81 | updater.say |
| S-1048 | Update screen in a terminal | `update.sh open`: versions, command, confirm, output. The app itself uses only the quiet mode | lib/update.sh:42, 200 | none |
| S-1049 | Old plugin id | An update from before the id changed moves the folder and renames the entry in shell.json with a backup | lib/update.sh:144 | none |
| S-1050 | SLACKQS_UPDATE_DEV=1 | Takes any version on GitHub as newer, to see the button | core/Updater.qml:25 | none |

## i18n and formats

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1051 | Language default | `LANG` starting with "pt" gives pt-BR, else English; the `lang` setting wins | Service.qml:78 | app.lang, app.tr |
| S-1052 | Clock default | 24h by default; "12h" setting changes it | Service.qml:79 | app.clock24 |
| S-1053 | Two languages | English and Brazilian Portuguese for every text and date | lib/Util.js:69; Service.qml:78 | app.tr |
| S-1054 | Format: day divider | "Today", "Yesterday", "Monday, September 28th", year if not this one | lib/Util.js:69 | U.dayLabel |
| S-1055 | Format: clock | "14:05" or "2:05 PM"; the work object stamp adds seconds | lib/Util.js:57 | U.time |
| S-1056 | Format: "today at" in text | "today at 10:20", "yesterday at 9:00", "on October 3rd" | lib/Util.js:84 | U.whenLabel |
| S-1057 | Format: message preview stamp | "Today at 7:53 AM", "Oct 3rd at 10:20 AM" | lib/Util.js:97 | U.atLabel |
| S-1058 | Format: shared message stamp | "2:44 AM" today, else "Oct 3rd at 10:20 AM" | lib/Util.js:110 | U.sharedStamp |
| S-1059 | Format: list stamp | "10:20", "Yesterday", "Mon", "Oct 3", "Oct 3, 2024" | lib/Util.js:124 | U.shortStamp |
| S-1060 | Format: relative time | "just now", "5 minutes ago", "Today at …", "Monday at …", "Oct 3rd at …" | lib/Util.js:136 | U.relative |
| S-1061 | Format: work object footer | "As of today at 3:58 PM", "As of Monday at …", "As of Oct 3rd" | lib/Util.js:158 | U.asOfLabel |
| S-1062 | Format: updated label | "Updated just now", "Updated 5 min ago", "Updated on Monday" | lib/Util.js:167 | U.updatedLabel |
| S-1063 | Format: long ago | "3 days ago", "2 years ago" | lib/Util.js:187 | U.ago |
| S-1064 | Format: pause end | "until 14:30", "until tomorrow, 8:00", "until Oct 17, 8:00" | lib/Util.js:200 | U.untilLabel |
| S-1065 | Format: status end | "Until today, 5:00 PM", "Until Friday, 9:00 AM", "Until Oct 20, 9:00 AM" | lib/Util.js:213 | U.statusUntil |
| S-1066 | File chooser | Omarchy's chooser, else zenity; message if neither exists or it did not open | lib/Util.js:646 | U.filePicker |

## Theme and motion

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1067 | Theme source | Base colors from the Omarchy shell; named colors from `~/.local/state/omarchy/current/theme/colors.toml`; both update live on theme change | Theme.qml:30, 133, 152 | theme.parsePalette |
| S-1068 | Palette keys and fallbacks | dark_background, darker_background, lighter_background, dark/light/bright_foreground, red, green, yellow, blue, magenta, cyan, orange; then color1 to color6; then fixed colors | Theme.qml:36 | theme.pick |
| S-1069 | Surface colors | Frame = darkest background plus 7% accent (10% in light themes); sidebar plus 4.5% (6%); pane = background; popup opaque | Theme.qml:54 | none |
| S-1070 | Contrast text | Text on a fill is #1a1d21 or white by luminance 0.55 | Theme.qml:27 | theme.onColor |
| S-1071 | Type scale | text 14, small 12, tiny 11, title 16, header 18, huge 24, icon 15, emoji 18; scaled by zoom and by the shell base size / 12; minimum 8 | Theme.qml:107 | theme.px |
| S-1072 | Corner radius | Follows the shell's corner radius; small max 6, card between 4 and 10 | Theme.qml:124 | none |
| S-1073 | Zoom | 0.7 to 1.6; scales all sizes and text | Theme.qml:127, Shortcuts.qml:13 | app.zoom |

## Shared controls

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1074 | Menu card | Width from the longest row, 200 to 420 px; kept 4 px inside the window; item 30 px, 46 px with a description | MenuLayer.qml:53, 100 | win.menu |
| S-1075 | Menu keyboard | Up and Down skip headers and disabled items and wrap; Enter runs; Esc closes | MenuLayer.qml:68 | none |
| S-1076 | Menu dismiss | A press or wheel outside closes it | MenuLayer.qml:83 | none |
| S-1077 | Submenu | Opens on hover beside its row, on the left side when there is no room; moving to another row closes it | MenuLayer.qml:41, 256 | none |
| S-1078 | Menu item look | Hot item filled with accent, or red for danger; disabled 45%; check mark column; hint text at the right | MenuLayer.qml:184 | none |
| S-1079 | Menu reactions row | Round 34 px emoji buttons as the first row of a message menu | MenuLayer.qml:163 | none |
| S-1080 | Smooth wheel | Each notch adds to a target; the list eases to it per frame; stops when something else moves the list. Default 200 px per notch, touchpad x2 | SmoothWheel.qml:10 | none |
| S-1081 | Glide scroll | Animated jump: 240 to 340 ms OutCubic; from farther than 1.5 views it starts 0.6 view short; corrects its end up to twice (160 ms); user scroll stops it | Glide.qml:12 | none |
| S-1082 | Thin scrollbar | 6 px, fades in 200 ms while scrolling or while the mouse is over the list; minimum thumb 6% | ThinScroll.qml:8 | none |
| S-1083 | Spinner | Ring with a rotating 100 degree arc, 800 ms per turn; stops off screen | Spinner.qml:36 | app.onScreen |
| S-1084 | Avatar | Rounded square, corner 22% of size. Initials on a color from the user id if no photo; 200 ms wait before initials and a 120 ms fade over them; a smaller cached size is shown stretched while loading | Avatar.qml:14, 41, 72 | app.photoFile |
| S-1085 | Deactivated avatar | Photo in grayscale and hollow presence ring | Avatar.qml:32, 100 | user.deleted |
| S-1086 | Slack system avatar | USLACK shows the Slack logo without a square | Avatar.qml:35 | none |
| S-1087 | Buttons | Kinds: primary, secondary, danger, green, ghost; focus ring 2 px; Enter or Space clicks; disabled 45% | SButton.qml:8 | none |
| S-1088 | Icon button | 28 px default, tooltip, active and press fills, disabled 40%; icon centered by its ink | IconButton.qml:7, Glyph.qml:8 | none |
| S-1089 | Text field | 1 px border, 2 px accent border on focus, optional leading icon | SField.qml:6 | none |
| S-1090 | Text area | Same look, 84 px default height, wraps | SArea.qml:6 | none |
| S-1091 | Labeled switch | 36 x 20 with optional hint; whole row clicks; 120 ms knob animation | Switch2.qml:5 | none |
| S-1092 | Radio list | Rows with dot, label, hint and an optional action button | Choice.qml:5 | none |
| S-1093 | Header tab | Icon and label, 2 px accent underline when active | HeaderTab.qml:5 | none |
| S-1094 | Format button | 28 px; states active, dim (not available), underlined | FmtButton.qml:9 | none |
| S-1095 | Bubble tooltip | Arrow bubble above the item, or below when there is no room; 8 px from window edges; 400 ms delay; theme tooltip colors | BubbleTip.qml:13 | none |
| S-1096 | Edge pill | Rounded pill with arrow and text over a list edge; red for mentions | EdgePill.qml:5 | none |
| S-1097 | Rounded clip | Panels, avatars and cards clip their content to rounded corners | Clip.qml:7 | none |

## Data, cache and environment

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1098 | Settings save delay | Settings are saved 600 ms after the last change, and on exit | Service.qml:134, 1276 | app.setSetting |
| S-1099 | Per-workspace settings | Under `teams.<id>`: lastConv, collapsed, drafts, sentLog. Not written for a workspace already signed out | Service.qml:159 | app.setTeamSetting |
| S-1100 | Photo cache | Avatars load from disk by URL hash, so a known photo shows without initials first; missing ones are fetched 24 per batch, and avatars refresh 120 ms after they land | Service.qml:1111, 1144, 1165 | app.photoFile |
| S-1101 | Broken photo | A cached photo that does not decode is deleted and fetched again | Service.qml:1134 | app.photoFailed |
| S-1102 | Cache expiry | Files, photos and pasted images unused for 7 days are deleted at start | Service.qml:1270 | lifecycle |
| S-1103 | Private folders | Config, cache and runtime dirs are set to 0700, accounts.json to 0600, on each start | Service.qml:1252 | lifecycle |
| S-1104 | Runtime dir storage | Team caches and the sign-in profile live in XDG_RUNTIME_DIR; fallback to cache and data dirs | Service.qml:34 | app.runDir |
| S-1105 | Demo mode | SLACKQS_DEMO=1 runs with pretend accounts; accounts are never saved | Service.qml:204, 243 | Demo.accounts |
| S-1106 | Open at start | SLACKQS_OPEN=1 opens the window with the shell | Service.qml:398 | app.windowOpen |
| S-1107 | Media support probe | Video and audio play inline only if QtMultimedia exists; otherwise they stay file cards | Service.qml:62 | app.canPlayMedia |

## Known gaps

| ID | Feature | Exact behavior | Source | Core |
|---|---|---|---|---|
| S-1108 | Section menu: Manage conversations | Not implemented in omaslack: dialog with checkboxes to choose the conversations of a section | BACKLOG.md:3 | none |
| S-1109 | Section menu: Share | Not implemented: Slack shares a section with other people | BACKLOG.md:7 | none |
| S-1110 | Thread replies while the socket is down | Not announced | BACKLOG.md:9 | none |
| S-1111 | Keyword notifications | "My keywords" is not supported | BACKLOG.md:10 | none |
| S-1112 | Huddles and calls | Not supported | README.md:239 | none |


## Coverage check

Every `ui/*.qml` file and every manifest setting, with the rows that cover it.

| ui file | Rows | First IDs |
|---|---|---|
| ActivityList.qml | 20 | S-627, S-628, S-629 |
| AppWindow.qml | 24 | S-064, S-065, S-066 |
| AttachmentView.qml | 8 | S-387, S-388, S-389 |
| Autocomplete.qml | 7 | S-523, S-524, S-525 |
| Avatar.qml | 3 | S-1084, S-1085, S-1086 |
| Badge.qml | 1 | S-143 |
| BlockBox.qml | 1 | S-385 |
| BlockControl.qml | 7 | S-369, S-371, S-372 |
| BubbleTip.qml | 1 | S-1095 |
| Choice.qml | 1 | S-1092 |
| Clip.qml | 1 | S-1097 |
| Composer.qml | 57 | S-458, S-459, S-460 |
| ConversationIntro.qml | 6 | S-249, S-250, S-251 |
| ConversationView.qml | 23 | S-220, S-221, S-222 |
| DialogFrame.qml | 3 | S-741, S-742, S-743 |
| DialogHost.qml | 1 | S-084 |
| DlgAbout.qml | 4 | S-747, S-748, S-749 |
| DlgAccount.qml | 21 | S-840, S-841, S-842 |
| DlgAddEmoji.qml | 4 | S-530, S-531, S-532 |
| DlgAddWorkspace.qml | 1 | S-033 |
| DlgAppApproval.qml | 3 | S-768, S-769, S-770 |
| DlgBlockPick.qml | 6 | S-373, S-374, S-375 |
| DlgBrowse.qml | 13 | S-751, S-752, S-753 |
| DlgConfirm.qml | 3 | S-744, S-745, S-746 |
| DlgDetails.qml | 29 | S-697, S-698, S-699 |
| DlgForward.qml | 6 | S-771, S-772, S-773 |
| DlgInvite.qml | 5 | S-782, S-783, S-784 |
| DlgLink.qml | 2 | S-739, S-740 |
| DlgNewChannel.qml | 4 | S-764, S-765, S-766 |
| DlgNewMessage.qml | 5 | S-777, S-778, S-779 |
| DlgNewSection.qml | 3 | S-726, S-727, S-728 |
| DlgPause.qml | 5 | S-861, S-862, S-863 |
| DlgPeople.qml | 5 | S-787, S-788, S-789 |
| DlgPreferences.qml | 26 | S-801, S-802, S-803 |
| DlgProfileEdit.qml | 6 | S-792, S-793, S-794 |
| DlgRenameSection.qml | 1 | S-729 |
| DlgShortcuts.qml | 3 | S-798, S-799, S-800 |
| DlgSnippet.qml | 6 | S-733, S-734, S-735 |
| DlgStatus.qml | 8 | S-866, S-867, S-868 |
| DlgWorkspaces.qml | 3 | S-123, S-124, S-125 |
| DmsList.qml | 15 | S-613, S-614, S-615 |
| DownloadsCard.qml | 5 | S-608, S-609, S-610 |
| DraftsView.qml | 10 | S-662, S-663, S-664 |
| EdgePill.qml | 1 | S-1096 |
| EmojiIcon.qml | 1 | S-545 |
| EmojiPicker.qml | 11 | S-534, S-535, S-536 |
| EmojiTip.qml | 1 | S-347 |
| FileList.qml | 9 | S-575, S-576, S-577 |
| FileTypeIcon.qml | 1 | S-584 |
| FilesList.qml | 20 | S-585, S-586, S-587 |
| FmtButton.qml | 1 | S-1094 |
| Glide.qml | 1 | S-1081 |
| Glyph.qml | 1 | S-1088 |
| HeaderTab.qml | 1 | S-1093 |
| IconButton.qml | 1 | S-1088 |
| ImageViewer.qml | 13 | S-428, S-429, S-430 |
| LaterList.qml | 15 | S-647, S-648, S-649 |
| LoginView.qml | 12 | S-023, S-024, S-025 |
| MediaView.qml | 11 | S-417, S-418, S-419 |
| MenuLayer.qml | 7 | S-084, S-1074, S-1075 |
| MessageBody.qml | 27 | S-336, S-353, S-354 |
| MessageItem.qml | 56 | S-269, S-274, S-275 |
| MessageList.qml | 15 | S-259, S-260, S-261 |
| MessageToolbar.qml | 7 | S-300, S-301, S-302 |
| PinsList.qml | 2 | S-239, S-240 |
| PresenceDot.qml | 4 | S-835, S-836, S-837 |
| ProfilePane.qml | 25 | S-672, S-673, S-674 |
| Rail.qml | 45 | S-043, S-085, S-086 |
| RailTab.qml | 1 | S-113 |
| ReactionTip.qml | 1 | S-333 |
| Reactions.qml | 2 | S-332, S-334 |
| ReadOnlyNotice.qml | 3 | S-246, S-247, S-248 |
| RichText.qml | 6 | S-346, S-347, S-348 |
| SArea.qml | 1 | S-1090 |
| SButton.qml | 1 | S-1087 |
| SField.qml | 1 | S-1089 |
| SearchOverlay.qml | 29 | S-546, S-547, S-548 |
| SectionField.qml | 2 | S-726, S-727 |
| SharedMessageView.qml | 2 | S-396, S-397 |
| Shortcuts.qml | 30 | S-875, S-876, S-877 |
| Sidebar.qml | 49 | S-043, S-131, S-132 |
| SidebarRow.qml | 27 | S-134, S-135, S-136 |
| SlackImage.qml | 1 | S-398 |
| SmoothWheel.qml | 1 | S-1080 |
| SnippetView.qml | 8 | S-408, S-409, S-410 |
| Spinner.qml | 1 | S-1083 |
| StatusTip.qml | 1 | S-839 |
| Switch2.qml | 1 | S-1091 |
| Theme.qml | 7 | S-1067, S-1068, S-1069 |
| ThinScroll.qml | 1 | S-1082 |
| ThreadPane.qml | 7 | S-441, S-442, S-443 |
| ThreadSummary.qml | 1 | S-297 |
| ThreadsView.qml | 10 | S-448, S-449, S-450 |
| TopBar.qml | 7 | S-213, S-214, S-215 |
| TypingDots.qml | 1 | S-243 |
| UnreadsSwitch.qml | 1 | S-130 |
| WorkObjectView.qml | 9 | S-399, S-400, S-401 |
| WorkspaceIcon.qml | 1 | S-090 |

| Manifest setting | Row |
|---|---|
| `iconStyle` | S-926 |
| `glyph` | S-927 |
| `glyphSize` | S-928 |
| `glyphOffsetY` | S-929 |
| `badge` | S-930 |
| `badgeLayout` | S-931 |
| `dmColor` | S-932 |
| `channelColor` | S-933 |
| `channelBadge` | S-934 |
| `badgeScale` | S-935 |
| `tintWhenUnread` | S-936 |
| `hideMode` | S-937 |
| `specialWorkspace` | S-938 |
| `openInSpecial` | S-939 |
| `autoStart` | S-940 |
| `launchForeground` | S-941 |
| `dimWhenClosed` | S-942 |
| `hideWhenNotRunning` | S-943 |
| `middleClickCloses` | S-944 |
| `hoverPreview` | S-945 |
| `previewRows` | S-946 |
| `previewMessages` | S-947 |
| `previewChannels` | S-948 |
| `channelMentionsOnly` | S-949 |
| `showReactions` | S-950 |
| `showThreads` | S-951 |
| `notifications` | S-952 |
| `notificationText` | S-953 |
| `mutedIndicator` | S-954 |
