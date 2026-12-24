# WhatsApp feature inventory (omawhats 0.3.9)

Source: `/home/leonavas/projects/personal/omawhats`, read file by file. 690 rows in 53 areas; one row is one testable behavior.

- **Source** is relative to the omawhats root. Files of `ui/` have no folder (`Rail.qml:71` is `ui/Rail.qml:71`).
- **Bridge** is the command that the behavior sends, or the event it reads. The contract is in [whatsapp-bridge.md](whatsapp-bridge.md).
- UI strings are quoted in English. Each one also has a pt-BR text at the same line.
- Sizes are in px at zoom 100%.
- The app is for one account. In the new app, each row that reads or writes account data must be per account.

## Areas

| Area | Rows | IDs |
|---|---|---|
| Build and login | 19 | W-001 to W-019 |
| Connection and bridge process | 8 | W-020 to W-027 |
| Main window layout | 17 | W-028 to W-044 |
| Rail | 8 | W-045 to W-052 |
| Notices above the chats | 8 | W-053 to W-060 |
| Chat list | 30 | W-061 to W-090 |
| Chat list filters and menu | 13 | W-091 to W-103 |
| Chat menu | 15 | W-104 to W-118 |
| Search | 14 | W-119 to W-132 |
| New chat | 10 | W-133 to W-142 |
| Starred messages | 3 | W-143 to W-145 |
| Start screen | 5 | W-146 to W-150 |
| Conversation header | 25 | W-151 to W-175 |
| Message list | 23 | W-176 to W-198 |
| Selection mode | 11 | W-199 to W-209 |
| Bubble frame | 25 | W-210 to W-234 |
| Text messages | 12 | W-235 to W-246 |
| Photos, videos and GIFs | 18 | W-247 to W-264 |
| Albums | 10 | W-265 to W-274 |
| Voice notes and audio | 10 | W-275 to W-284 |
| Other message types | 23 | W-285 to W-307 |
| Polls | 8 | W-308 to W-315 |
| Group notices | 18 | W-316 to W-333 |
| Message menu | 14 | W-334 to W-347 |
| Message box | 18 | W-348 to W-365 |
| Mentions | 5 | W-366 to W-370 |
| Emoji by name | 3 | W-371 to W-373 |
| Link preview before sending | 4 | W-374 to W-377 |
| Attachments | 17 | W-378 to W-394 |
| Voice recording | 6 | W-395 to W-400 |
| Emoji and sticker panel | 11 | W-401 to W-411 |
| Media viewer | 13 | W-412 to W-424 |
| Info panel: contact and group | 23 | W-425 to W-447 |
| Info panel: business | 8 | W-448 to W-455 |
| Info panel: search in the chat | 4 | W-456 to W-459 |
| Info panel: media, links and docs | 5 | W-460 to W-464 |
| Message info | 6 | W-465 to W-470 |
| Account menu | 17 | W-471 to W-487 |
| Profile and about dialogs | 12 | W-488 to W-499 |
| Other dialogs | 17 | W-500 to W-516 |
| Settings | 25 | W-517 to W-541 |
| Keyboard shortcuts | 19 | W-542 to W-560 |
| Menus and shared controls | 15 | W-561 to W-575 |
| Desktop notifications | 9 | W-576 to W-584 |
| Window, scratchpad and IPC | 18 | W-585 to W-602 |
| Files and system | 5 | W-603 to W-607 |
| Bar widget | 10 | W-608 to W-617 |
| Bar hover card | 12 | W-618 to W-629 |
| Bar menu | 16 | W-630 to W-645 |
| Bar settings (manifest) | 24 | W-646 to W-669 |
| Updater | 7 | W-670 to W-676 |
| Language and formats | 6 | W-677 to W-682 |
| Theme, zoom and motion | 8 | W-683 to W-690 |

## Build and login

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-001 | Login screen shown when not linked | The login view replaces the whole app while no account is linked (`qr`, `pairing`, `logged_out`, build states) | AppWindow.qml:161-166; core/Store.qml:23 | event `state` |
| W-002 | Brand | Logo and name at the top of the login screen | LoginView.qml:21 | - |
| W-003 | Building state | Title "Getting WhatsApp ready"; text explains that the bridge compiles on the computer the first time (1 to 2 minutes) | LoginView.qml:67; LoginView.qml:89 | - |
| W-004 | Building spinner | Spinner with "Compiling…" in place of the QR code | LoginView.qml:178-186 | - |
| W-005 | Loading spinner | Spinner with "Loading…" until the first QR code arrives | LoginView.qml:186 | event `qr` |
| W-006 | No compiler state | Title "WhatsApp couldn't start"; text "Neither mise nor Go were found. Install one of them and try again." | LoginView.qml:68; LoginView.qml:92 | - |
| W-007 | Build failed state | Same title; text gives the log path `~/.local/share/omawhats/bridge.log` | LoginView.qml:93 | - |
| W-008 | Try again button | Shown only after a failed start; starts the build again | LoginView.qml:102; core/Bridge.qml:34 | - |
| W-009 | QR steps | Title "Steps to log in" and 4 numbered steps: open WhatsApp, Menu or Settings, Linked devices then Link device, scan | LoginView.qml:70; LoginView.qml:120-123 | - |
| W-010 | QR code | Drawn from the rows of the event, #122e31 on white in both themes, logo in the center; it changes when the bridge sends a new one | LoginView.qml:194-231 | event `qr` |
| W-011 | Switch to phone number | Link "Log in with phone number ›", underlined on hover; clears the code and the error | LoginView.qml:153 | - |
| W-012 | Switch back to QR | The same link reads "Log in with QR code ›" in phone mode | LoginView.qml:153 | - |
| W-013 | Phone number field | Title "Enter phone number"; the field starts with "+55 "; Enter sends | LoginView.qml:119; LoginView.qml:247-268 | `pair_phone` |
| W-014 | Next button | Sends the typed number | LoginView.qml:266 | `pair_phone` |
| W-015 | Phone number error | Red text under the field: invalid number, or no code for this number | LoginView.qml:269-275; lib/Labels.js:156-157 | event `error` (`pair_phone_number`, `pair_phone`) |
| W-016 | Pairing code | Title "Enter code on phone"; the code shows one character per box, with 4 steps for the phone | LoginView.qml:114-117; LoginView.qml:280 | event `pair_code` |
| W-017 | Encryption footer on login | "Your personal messages are end-to-end encrypted" with a lock | LoginView.qml:300-308 | - |
| W-018 | Data of another account cleared | When the linked account changes or logs out, chats, history, profiles, searches, player, dialogs, menus, viewer and info panel are all reset | core/Store.qml:459; AppWindow.qml:37-50 | event `state` |
| W-019 | Legacy folder rename | Old `whatsapp-claude` data folders are renamed at start; folders are 0700 and files 0600 | Service.qml:693-699 | - |

## Connection and bridge process

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-020 | Connection states | starting, pairing, connecting, ready, offline, logged_out, replaced | core/Store.qml:22; core/Store.qml:526 | event `state` |
| W-021 | Bridge restart | When the process ends, it starts again after 2, 4, 8, 16, then 30 s | core/Bridge.qml:75-82 | - |
| W-022 | Command queue | Commands sent before the bridge is up wait in a queue of up to 500 | core/Bridge.qml:28 | - |
| W-023 | Manual start | Opening the window starts the bridge when it does not run | Service.qml:158-161 | - |
| W-024 | Quit | Hides the window and ends the bridge process (SIGTERM); the account stays linked | Service.qml:162-165; core/Bridge.qml:41-44 | - |
| W-025 | Presence follows the window | "available" while the window has focus, "unavailable" otherwise and after each reconnect | core/Store.qml:308-311; core/Store.qml:535 | `presence` |
| W-026 | Refresh after a gap | On `refresh`, or on reconnect, the open chat is asked again without losing what is on screen | core/Store.qml:536; core/Store.qml:622-633 | event `refresh`; `history` |
| W-027 | Error codes as toasts | 34 bridge error codes map to a text in both languages; an unknown code gives "Something went wrong" | core/Store.qml:772; lib/Labels.js:124-162 | event `error` |

## Main window layout

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-028 | Four-part layout | Rail (64 px), side panel, conversation, info panel | AppWindow.qml:173-246; Theme.qml:140 | - |
| W-029 | Window size | 1280 x 820 by default; minimum 760 x 500 (scaled by zoom) | AppWindow.qml:56-58 | - |
| W-030 | Window size remembered | Saved 1.2 s after the last resize (`windowWidth`, `windowHeight`) | AppWindow.qml:341-348 | - |
| W-031 | Side panel auto width | 32% of the window, between 340 and 480 px (`sideWidth` 0) | AppWindow.qml:182-187 | - |
| W-032 | Side panel drag | The grip sets the width between 300 px and 50% of the window; it is remembered | AppWindow.qml:197-214 | - |
| W-033 | Side panel reset | Double click on the grip goes back to auto width | AppWindow.qml:215 | - |
| W-034 | Side panel grip hover | The grip shows the accent color at 0.6 on hover and drag | AppWindow.qml:217 | - |
| W-035 | Info panel width | 36% of the window, between 340 and 460 px; no drag | AppWindow.qml:225 | - |
| W-036 | Window title | "(N) Omawhats", N is the number of unread chats, muted and archived aside; "Omawhats" when 0 | AppWindow.qml:54 | event `chats` |
| W-037 | Toast | Text at the bottom, 3.8 s, fade 180 ms; a new toast replaces the old one | AppWindow.qml:288-316 | - |
| W-038 | Esc order | Esc closes the info panel first, then the side drawer, then the open chat | AppWindow.qml:150 | - |
| W-039 | Info panel closes with the chat | A change of chat closes the info panel, except its media view when it is of the new chat | AppWindow.qml:141 | - |
| W-040 | Overlay order | Dialogs 800, media viewer 850, account menu 870, menus 900, toast 950 | AppWindow.qml:255; AppWindow.qml:280; AppWindow.qml:292; DialogHost.qml:37; MenuLayer.qml:17 | - |
| W-041 | File chooser | `omarchy-file-select` picks the files (one or many, with a filter) | AppWindow.qml:78-87; AppWindow.qml:323-333 | - |
| W-042 | File chooser missing | Exit 127: toast "The file chooser needs a newer Omarchy (omarchy-file-select)." | AppWindow.qml:335 | - |
| W-043 | File chooser failure | Exit 2: toast "The file chooser didn't open." | AppWindow.qml:336 | - |
| W-044 | Files for another chat dropped | When the chat changes while the file chooser is open, the files are ignored | Composer.qml:286-288 | - |

## Rail

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-045 | Chats button | Opens the chat list; on for chats, archived and new chat; tip "Chats" | Rail.qml:71-77 | - |
| W-046 | Chats badge | Number of unread chats, not muted and not archived; "99+" above 99 | Rail.qml:75; core/Store.qml:73-91 | event `chats` |
| W-047 | Starred button | Opens the starred messages; tip "Starred messages" | Rail.qml:78-83 | `starred` |
| W-048 | Settings button | Opens the settings; tip "Settings" | Rail.qml:91-97 | - |
| W-049 | Connection dot on Settings | Dot on the icon while the connection is not `ready` | Rail.qml:95 | event `state` |
| W-050 | Your photo | At the foot of the rail; a click opens or closes the account menu; tip "You · Alt+S" | Rail.qml:98-137 | `avatar` |
| W-051 | Ring on your photo | Ring in the text color, 2 px, while the account menu is open | Rail.qml:101-107 | - |
| W-052 | Update badge | Green badge on your photo: ↑ when a version is available, ↻ when a shell restart is needed | Rail.qml:115-134 | - |

## Notices above the chats

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-053 | Offline notice | "Computer not connected" and "Make sure your computer has an active internet connection." | Notices.qml:86-94 | event `state` |
| W-054 | Connecting notice | "Connecting…" while the bridge tries again, only after it was connected once | Notices.qml:88; Notices.qml:92 | event `state` |
| W-055 | Replaced notice | "WhatsApp is open on another window"; no action button | Notices.qml:91 | event `state` |
| W-056 | Notifications paused notice | "Notifications are paused" with a Resume link | Notices.qml:95-103 | - |
| W-057 | Sync notice | "Syncing older messages… N%" and "Keep your phone connected." while 0 ≤ N < 100 | Notices.qml:104-111 | event `sync` |
| W-058 | Update available notice | "Update available", "Version X." and "Click to update"; the whole card is clickable | Notices.qml:68-83 | - |
| W-059 | Updating notice | "Updating to X…", opacity 0.7, no click | Notices.qml:75-78 | - |
| W-060 | Update installed notice | "Version X installed" and "Restart the shell to use it"; a click restarts the shell | Notices.qml:76-82 | - |

## Chat list

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-061 | Header | "WhatsApp" with the New chat and Menu buttons | ChatsView.qml:74-115 | - |
| W-062 | New chat button | Opens the new chat drawer; tip "New chat" | ChatsView.qml:95-97 | - |
| W-063 | Order | Pinned chats first (by pin order), then by the time of the last message | core/Store.qml:57 | event `chats` |
| W-064 | Row picture | Round photo, else initials, else silhouette | ChatRow.qml:38-45; Avatar.qml:5 | `avatar` |
| W-065 | Row name | Medium weight when unread; elided | ChatRow.qml:75-85 | - |
| W-066 | Verified badge | Blue check beside the name of verified chats | ChatRow.qml:86-93 | - |
| W-067 | Row time | Clock today, "Yesterday", weekday below 7 days, then the date | ChatRow.qml:63; lib/Util.js:49 | - |
| W-068 | Row time color | Accent and medium weight when unread and not muted | ChatRow.qml:64-67 | - |
| W-069 | Last message ticks | Ticks for your messages, except deleted, system and call | ChatRow.qml:152 | event `status` |
| W-070 | Last message kind icon | Camera, video, mic, document and the others before the text | ChatRow.qml:158; lib/Labels.js:21 | - |
| W-071 | Missed call in red | Icon in the danger color when the last message is a missed call | ChatRow.qml:162 | - |
| W-072 | Played voice note icon | The mic is in the read color when the note was played | ChatRow.qml:163 | event `status` |
| W-073 | Author prefix | "Name: " before the text in groups | ChatRow.qml:187-190 | - |
| W-074 | Formatted preview | Bold, italic, strike, code and mentions are drawn in the preview | ChatRow.qml:188; lib/Format.js:166 | - |
| W-075 | Typing in the row | "typing…" or "recording audio…" in accent in place of the text | ChatRow.qml:175-181 | event `typing` |
| W-076 | Typing in a group row | "Ana is typing…" | ChatRow.qml:180 | event `typing` |
| W-077 | Draft in the row | "Draft: " in accent, then the draft; not for the open chat | ChatRow.qml:149; ChatRow.qml:183-184 | - |
| W-078 | Muted icon | Bell off when the chat is muted | ChatRow.qml:103 | - |
| W-079 | Pin icon | Pin when the chat is pinned | ChatRow.qml:104 | - |
| W-080 | Unread badge | Count, "999+" above 999; grey when muted | ChatRow.qml:105-122 | event `chats` |
| W-081 | Marked unread dot | Badge without number when only marked as unread | ChatRow.qml:109-116 | event `chats` |
| W-082 | Row hover | Hover background and a chevron at the right | ChatRow.qml:35; ChatRow.qml:124 | - |
| W-083 | Row selected | The open chat keeps the selected background | ChatRow.qml:35 | - |
| W-084 | Row click | Opens the chat, clears a search from results, and focuses the message box | ChatsView.qml:277-284 | `history`, `subscribe` |
| W-085 | Row menu | Right click on the row, or a click on the chevron; the chevron stays while the menu is open | ChatRow.qml:203-208 | - |
| W-086 | Encryption footer | "Your personal messages are end-to-end encrypted" at the end of the list | ChatsView.qml:228-243 | - |
| W-087 | Archived row | On top of the list, with the number of unread archived chats (muted ones aside); only in the All filter and when an archived chat exists | ChatsView.qml:168-200 | - |
| W-088 | Archived drawer | Title "Archived", back arrow, the archived chats | ChatsView.qml:118 | - |
| W-089 | Archived explanation | "These chats stay archived when new messages are received…" at the top | ChatsView.qml:204-211 | - |
| W-090 | Smooth wheel | Wheel step of 130 px with easing | ChatsView.qml:160; WheelScroll.qml:10 | - |

## Chat list filters and menu

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-091 | All chip | Shows all non-archived chats; default | ChatsView.qml:140 | - |
| W-092 | Unread chip | Shows chats with unread or marked, with their count; a second click goes back to All | ChatsView.qml:141 | - |
| W-093 | Unread keeps the open chat | The open chat stays in the Unread filter after it is read | ChatsView.qml:42 | - |
| W-094 | Favorites chip | Shows favorite chats; a second click goes back to All | ChatsView.qml:142 | - |
| W-095 | Groups chip | Shows groups; a second click goes back to All | ChatsView.qml:143 | - |
| W-096 | Chips hidden while searching | The chips go away when the search has text | ChatsView.qml:139 | - |
| W-097 | Empty Unread | "No unread chats" | ChatsView.qml:257 | - |
| W-098 | Empty Favorites | "Add people or groups to your favorites from a chat's menu" | ChatsView.qml:258 | - |
| W-099 | Empty Groups | "No groups" | ChatsView.qml:259 | - |
| W-100 | Menu: Starred messages | Opens the starred drawer | ChatsView.qml:106 | `starred` |
| W-101 | Menu: Mark all as read | Marks each unread or marked chat as read, archived ones too; disabled when there is no unread chat | ChatsView.qml:107-108 | `chat_action` read |
| W-102 | Menu: Settings | Opens the settings drawer | ChatsView.qml:109 | - |
| W-103 | Menu: Log out | In red; opens the log out dialog | ChatsView.qml:111 | `logout` |

## Chat menu

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-104 | Archive chat | Shown when the chat is not archived | AppWindow.qml:116 | `chat_action` archive |
| W-105 | Unarchive chat | Shown when the chat is archived | AppWindow.qml:115 | `chat_action` unarchive |
| W-106 | Mute: 8 hours | In the "Mute notifications" submenu | AppWindow.qml:119 | `chat_action` mute, secs 28800 |
| W-107 | Mute: 1 week | In the "Mute notifications" submenu | AppWindow.qml:120 | `chat_action` mute, secs 604800 |
| W-108 | Mute: Always | In the "Mute notifications" submenu | AppWindow.qml:121 | `chat_action` mute, secs 0 |
| W-109 | Unmute notifications | Replaces the submenu when the chat is muted | AppWindow.qml:117 | `chat_action` unmute |
| W-110 | Pin chat | Not for archived chats | AppWindow.qml:124 | `chat_action` pin |
| W-111 | Pin limit | A fourth pin gives the toast "You can only pin up to 3 chats" | lib/Labels.js:132 | event `error` `pin_limit` |
| W-112 | Unpin chat | Shown when the chat is pinned | AppWindow.qml:123 | `chat_action` unpin |
| W-113 | Mark as read | Shown when the chat is unread or marked | AppWindow.qml:125 | `chat_action` read |
| W-114 | Mark as unread | Shown when the chat is read | AppWindow.qml:126 | `chat_action` unread |
| W-115 | Add to Favorites | Shown when the chat is not a favorite | AppWindow.qml:128 | `chat_action` favorite |
| W-116 | Remove from Favorites | Shown when the chat is a favorite | AppWindow.qml:127 | `chat_action` unfavorite |
| W-117 | Clear chat | Opens the confirmation | AppWindow.qml:130 | `chat_action` clear |
| W-118 | Delete chat | In red; opens the confirmation | AppWindow.qml:131 | `chat_action` delete |

## Search

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-119 | Search field | "Search or start a new chat"; the magnifier becomes a back arrow with focus or text (a click on it clears and leaves); 2 px accent border with focus | ChatsView.qml:122-131; SearchPill.qml:19-36 | - |
| W-120 | Clear button | ✕ shows when there is text; the focus stays in the field | SearchPill.qml:81-93 | - |
| W-121 | Esc in the search | Clears the text and leaves the field | SearchPill.qml:50 | - |
| W-122 | Enter in the search | Opens the first chat that matches; contacts and messages are not opened by Enter | ChatsView.qml:129 | - |
| W-123 | Down in the search | Gives the focus to the chat list (hidden while the search has text, so the results have no keyboard navigation) | ChatsView.qml:130 | - |
| W-124 | Local chat matches | At once: name without accents or case, or a phone number with 3 or more digits; archived chats included; up to 50 | ChatsView.qml:33-38; SearchResults.qml:30 | - |
| W-125 | Search in contacts and messages | Asked 260 ms after the last key | ChatsView.qml:70 | `search` |
| W-126 | Results by section | Number, Chats, Contacts, Messages, each with an accent title | SearchResults.qml:23-43 | event `search` |
| W-127 | Phone number on WhatsApp | First row "Message this number" when the typed number is on WhatsApp and has no chat | SearchResults.qml:26; SearchResults.qml:90-97 | event `search` `number` |
| W-128 | Contact result | Photo, name and number; a click opens the chat | SearchResults.qml:80-87 | - |
| W-129 | Message result | Chat name, date, ticks for yours, author in groups, one line | SearchResults.qml:114-179 | - |
| W-130 | Match highlighted | The match is in accent; the text starts at most 24 characters before it, with "…" | SearchResults.qml:166-175 | - |
| W-131 | Message result click | Opens the chat at that message, with the flash | SearchResults.qml:180 | `history` |
| W-132 | No results | "No chats, contacts or messages found" | SearchResults.qml:100-107 | - |

## New chat

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-133 | Drawer | "New chat" with a back arrow; the search has the focus | NewChatView.qml:16; NewChatView.qml:48-52 | `contacts` |
| W-134 | Loading | Spinner until the contacts arrive | NewChatView.qml:78-82 | event `contacts` |
| W-135 | Message yourself | First row: your photo, "Name (You)" and "Message yourself" | NewChatView.qml:27; NewChatView.qml:104-112 | - |
| W-136 | Contacts by letter | "Contacts on WhatsApp", then a title for each letter, "#" for the others | NewChatView.qml:28-39 | - |
| W-137 | Filter | By name without accents, or number with 3 or more digits; the titles go away | NewChatView.qml:34 | - |
| W-138 | Message an unsaved number | 8 or more digits, only digits and phone marks: "Start a chat with this number" on top | NewChatView.qml:40-44; NewChatView.qml:114-122 | - |
| W-139 | Country code added | "55" is added when the number has 11 digits or fewer | NewChatView.qml:42 | - |
| W-140 | Enter | Opens the first contact or number | NewChatView.qml:60 | - |
| W-141 | Esc | Goes back to the chats | NewChatView.qml:59 | - |
| W-142 | Open | Goes back to the chats, opens the chat and focuses the box | NewChatView.qml:85-89 | `history` |

## Starred messages

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-143 | List | All chats, newest first: "Author › Chat", date, the message in a bubble of its side, up to 6 lines | StarredView.qml:9-81 | `starred`, event `starred` |
| W-144 | Click | Goes to the message in its chat | StarredView.qml:83 | `history` |
| W-145 | Empty state | Large star and the text on how to star | StarredView.qml:85-99 | - |

## Start screen

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-146 | Intro | With no chat open: laptop and phone art, "WhatsApp for Omarchy" and the text on linked devices | Intro.qml:44-56 | - |
| W-147 | Intro: New chat | Round button; opens the new chat drawer | Intro.qml:69 | - |
| W-148 | Intro: Starred | Round button; opens the starred drawer | Intro.qml:70 | - |
| W-149 | Intro: Settings | Round button; opens the settings drawer | Intro.qml:71 | - |
| W-150 | Intro encryption line | "Your personal messages are end-to-end encrypted" | Intro.qml:104 | - |

## Conversation header

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-151 | Photo and name | Round photo 40 px, name in medium weight, blue check when verified | Conversation.qml:135-165 | `avatar` |
| W-152 | Click on photo or name | Opens or closes the info panel; the whole left area is clickable | Conversation.qml:178-184 | `profile` |
| W-153 | Subtitle: typing | "typing…" or "recording audio…" in accent | Conversation.qml:211-214 | event `typing` |
| W-154 | Subtitle: who types in a group | "Ana is typing…" | Conversation.qml:213 | event `typing` |
| W-155 | Typing expires | Goes away after 15 s without news, on a message, or when offline; checked each 5 s | core/Store.qml:140-172; core/Store.qml:663 | event `typing` |
| W-156 | Subtitle: group members | Names of the members on one line, "You" for you, "~name" for unsaved | Conversation.qml:216-221 | `profile` |
| W-157 | Subtitle: group without members | "click here for group info" | Conversation.qml:222 | - |
| W-158 | Subtitle: yourself | "Message yourself" | Conversation.qml:224 | - |
| W-159 | Subtitle: official account | "Official WhatsApp account" | Conversation.qml:225 | - |
| W-160 | Subtitle: online | "online" | Conversation.qml:228 | `subscribe`, event `presence` |
| W-161 | Subtitle: last seen | "last seen today at 14:05", yesterday, or the date | Conversation.qml:229; lib/Util.js:80 | event `presence` |
| W-162 | Subtitle: contact without data | "click here for contact info" | Conversation.qml:230 | - |
| W-163 | Search button | Opens the search in the info panel; on while it is open; tip "Search" | Conversation.qml:191-196 | - |
| W-164 | Menu button | Three dots; tip "Menu" | Conversation.qml:197-203 | - |
| W-165 | Menu: Contact info | "Group info" in groups | Conversation.qml:237 | `profile` |
| W-166 | Menu: Select messages | Starts the selection mode with nothing selected | Conversation.qml:238 | - |
| W-167 | Menu: Mute 8 hours | Submenu of "Mute notifications" | Conversation.qml:244 | `chat_action` mute |
| W-168 | Menu: Mute 1 week | Submenu of "Mute notifications" | Conversation.qml:245 | `chat_action` mute |
| W-169 | Menu: Mute always | Submenu of "Mute notifications" | Conversation.qml:246 | `chat_action` mute |
| W-170 | Menu: Unmute notifications | When muted | Conversation.qml:242 | `chat_action` unmute |
| W-171 | Menu: Add to Favorites | When not a favorite | Conversation.qml:248 | `chat_action` favorite |
| W-172 | Menu: Remove from Favorites | When a favorite | Conversation.qml:247 | `chat_action` unfavorite |
| W-173 | Menu: Close chat | Goes to the start screen | Conversation.qml:250 | - |
| W-174 | Menu: Clear chat | Opens the confirmation | Conversation.qml:252 | `chat_action` clear |
| W-175 | Menu: Delete chat | In red; opens the confirmation | Conversation.qml:253 | `chat_action` delete |

## Message list

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-176 | Background and doodles | Chat color with the doodle tile (374 x 666), white or black by theme; the doodles can be off | Conversation.qml:109-124 | - |
| W-177 | History page | 60 messages; a cached chat shows at once and refreshes behind | core/Store.qml:181-190 | `history` |
| W-178 | Older pages | Loaded when the top is less than 600 px away | MessageList.qml:119; core/Store.qml:193 | `history` with `before` |
| W-179 | Older from the phone | When the local history ends, the phone is asked once; it gives up after 15 s | core/Store.qml:206-219 | `older`, event `older` |
| W-180 | Older spinner | Spinner on top while a page loads | MessageList.qml:186-195 | - |
| W-181 | Encryption note | At the start of the whole history: "🔒 Messages and calls are end-to-end encrypted…" | MessageRow.qml:97-124; lib/Model.js:29 | - |
| W-182 | Day chip | "Today", "Yesterday", weekday below 7 days, then the date | MessageRow.qml:63; lib/Util.js:59 | - |
| W-183 | Floating day | Day of the top message while you scroll; fade 200 ms, hides after 1.3 s | MessageList.qml:198-220 | - |
| W-184 | Unread band | "N unread messages" over the first unread; set once when the chat opens | MessageRow.qml:67-95; MessageList.qml:43-48 | - |
| W-185 | Open position | Opens on the unread band when there is one, else at the bottom | MessageList.qml:74-86 | - |
| W-186 | Follow the bottom | A new message scrolls down when you are at the bottom | MessageList.qml:88-90 | event `message` |
| W-187 | Follow your message | After you send, the list goes to the bottom and stays there for 2 s while sizes settle; a manual scroll cancels it | MessageList.qml:95-114 | - |
| W-188 | Back to bottom button | Round button, shown only when the newest message is fully out of view | MessageList.qml:59-69; MessageList.qml:222-246 | - |
| W-189 | New messages counter | Badge on that button with the messages that arrived while you were up | MessageList.qml:91; MessageList.qml:235-245 | event `message` |
| W-190 | Jump to a message | Loads up to 25 older pages until it finds the message, then centers it | MessageList.qml:141-155 | `history` |
| W-191 | Flash | The target row has a colored background for 1.6 s, 300 ms color animation | MessageList.qml:156; MessageRow.qml:161-166 | - |
| W-192 | Empty chat | "No messages here yet. Say hi!" | MessageList.qml:249-261 | - |
| W-193 | Smooth wheel | 160 px for each notch, touchpad x 2, eased at each frame | MessageList.qml:173; WheelScroll.qml:10 | - |
| W-194 | Runs of messages | Messages of one author on the same day, in sequence: 2 px gap, 12 px before the first; only the first has the tail and the name; a notice or a new day ends the run | MessageRow.qml:152; lib/Model.js:14-20 | - |
| W-195 | Group sender photo | 28 px photo at the first message of a run; a click opens the profile | MessageRow.qml:177-185 | `avatar`, `profile` |
| W-196 | Read on view | The chat is marked as read 350 ms after it is open with the window focused | core/Store.qml:298-307 | `read` |
| W-197 | Quiet read | With read receipts off, the read goes with `quiet` and sends no blue ticks | core/Store.qml:305 | `read` quiet |
| W-198 | Disappearing messages | Expired messages leave the list, quotes, results, viewer and player; checked each 1 s | core/Store.qml:425-456; core/Store.qml:495 | event `removed` |

## Selection mode

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-199 | Start | From the header menu, "Select" or "Delete" of a message | Conversation.qml:27-34; Bubble.qml:352-355 | - |
| W-200 | Checkboxes | A checkbox at the left of each row; a click anywhere on the row toggles it | MessageRow.qml:168-175; MessageRow.qml:254-262 | - |
| W-201 | Album selection | A click selects or clears the whole album | Conversation.qml:36-43 | - |
| W-202 | Bar | Replaces the message box: ✕, "N selected" and 4 actions; actions are disabled with 0 selected | Conversation.qml:305-360 | - |
| W-203 | Copy selected | One message: its text. More: one line each, "[14:05, 03/10/2026] Ana: text", oldest first | Conversation.qml:57-69 | - |
| W-204 | Copy result | Toast "Message copied", "N messages copied", or "No text to copy" (the clipboard stays as it was) | Conversation.qml:62-67 | - |
| W-205 | Star selected | Stars all; removes the star when all have it | Conversation.qml:341-346 | `star` |
| W-206 | Forward selected | Opens the forward dialog | Conversation.qml:347-352 | `forward` |
| W-207 | Delete selected | Opens the delete dialog | Conversation.qml:353-358 | `delete_msgs` |
| W-208 | Leave the selection | ✕ or Esc | Conversation.qml:48; Conversation.qml:312-318 | - |
| W-209 | Ctrl+C in the selection | Copies as the Copy button | Conversation.qml:49-51 | - |

## Bubble frame

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-210 | Sides and colors | Yours at the right (accent 30% dark, 20% light), others at the left; up to 72% of the width | MessageRow.qml:155; MessageRow.qml:196; Theme.qml:59-60 | - |
| W-211 | Tail | On the first of a run; that corner is square | Bubble.qml:42; Bubble.qml:92-112 | - |
| W-212 | Shadow | 1 px shadow under the bubble | Bubble.qml:82-91 | - |
| W-213 | Sender name | In groups, first of a run, one of 12 colors by hash; a click opens the profile | Bubble.qml:142-160; Theme.qml:101-107 | `profile` |
| W-214 | Unsaved sender | The phone number, then "~ name" in faint | Bubble.qml:150-169 | - |
| W-215 | Forwarded | "Forwarded" in italics with an arrow | Bubble.qml:122-139 | - |
| W-216 | Forwarded many times | When the count is 5 or more | Bubble.qml:133 | - |
| W-217 | Quote | Color bar, author ("You" for yours), up to 3 lines, kind icon, thumbnail | Quote.qml:9-77 | - |
| W-218 | Click on a quote | Goes to the original message, with the flash | Bubble.qml:177 | `history` |
| W-219 | Time | Bottom corner, 24h or 12h | MetaContent.qml:26 | - |
| W-220 | Edited | "Edited" before the time | MetaContent.qml:16-25 | event `message` |
| W-221 | Starred | Small star before the time | MetaContent.qml:15 | - |
| W-222 | Tick: pending | Clock while the message goes | Ticks.qml:14 | status 0 |
| W-223 | Tick: sent | One tick | Ticks.qml:14 | status 1 |
| W-224 | Tick: delivered | Two ticks | Ticks.qml:14 | status 2 |
| W-225 | Tick: read | Two ticks in the read color | Ticks.qml:15 | status ≥ 3 |
| W-226 | Tick: failed | Red mark | Ticks.qml:14-15 | status < 0 |
| W-227 | Status only goes up | A late lower status is ignored, except a failure | core/Store.qml:643 | event `status` |
| W-228 | Time over a photo | White on a gradient when there is no caption; hidden while the video bar shows | Bubble.qml:252-275 | - |
| W-229 | Time under a sticker | A small pill | Bubble.qml:276-293 | - |
| W-230 | Reactions pill | Under the bubble: up to 3 emoji, and the total when above 1 | MessageRow.qml:201-232 | event `reaction` |
| W-231 | Click on the reactions | Opens the reactions card next to the pill | MessageRow.qml:233 | - |
| W-232 | Quick react button | Round button beside the bubble on hover; not in selection mode or for messages that cannot have reactions | MessageRow.qml:236-251 | `react` |
| W-233 | Menu chevron | At the top right corner on hover | Bubble.qml:296-313 | - |
| W-234 | Right click | Opens the same menu at the pointer | Bubble.qml:314-318 | - |

## Text messages

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-235 | Formatting | `*bold*`, `_italic_`, `~strike~`, inline code and code blocks | lib/Format.js:79-97 | - |
| W-236 | Quotes and lists | "> " quote; "-", "*", "•" and "1." lists | lib/Format.js:97-150 | - |
| W-237 | Links | http, https, www, bare domains with a known TLD, and e-mail; a click opens the browser or mail | lib/Format.js:27-65; Bubble.qml:433-437; Service.qml:569 | - |
| W-238 | Mentions | Name in color; a click opens the profile | Bubble.qml:434; lib/Format.js:24 | `profile` |
| W-239 | Mention of everyone | "@everyone" or "@todos" | lib/Format.js:21 | - |
| W-240 | Read more | Texts above 2000 characters are cut, with "Read more" | Bubble.qml:430; Bubble.qml:435 | - |
| W-241 | Large emoji | 1, 2 or 3 emoji alone: 36, 32 or 28 px; not with quote or forward | Bubble.qml:226-238; lib/Model.js:51-52 | - |
| W-242 | Select text | With the mouse in the bubble; Ctrl+C copies it as plain text | Bubble.qml:444-459; Bubble.qml:493 | - |
| W-243 | Typing after a selection | A character, Backspace or Enter goes to the message box | Bubble.qml:460-481 | - |
| W-244 | Esc in a selection | Clears the selection, does not close the chat | Bubble.qml:470 | - |
| W-245 | Received link preview | Large picture (width ≥ 300 and ratio ≥ 1.2) or 84 px at the left; title 2 lines, description 2 or 3, site | Bubble.qml:204-209; LinkCard.qml:8-95 | event `message` `x.link` |
| W-246 | Click on the preview | Opens the link | LinkCard.qml:96 | - |

## Photos, videos and GIFs

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-247 | Size | Up to 330 x 400 px in the picture's shape, 150 px minimum width, cropped past that | VisualMedia.qml:37-42 | - |
| W-248 | Blurred thumbnail | The small thumbnail is blurred until the file comes; a video frame stays sharp | VisualMedia.qml:27-30; VisualMedia.qml:67-86 | event `thumb` |
| W-249 | Automatic photo download | When the setting is on, photos download as they show | VisualMedia.qml:49 | `download` auto |
| W-250 | Automatic download skipped | When the bridge skips it (size), the download button shows again | core/Store.qml:705 | event `media` |
| W-251 | Download button | Round button; spinner while busy; ↻ after a failure | VisualMedia.qml:127-135 | `download` |
| W-252 | Media not available | Toast "This media is no longer available" | core/Store.qml:702-725 | event `media` |
| W-253 | Click on a photo | Opens the viewer, and downloads when needed | VisualMedia.qml:169-170 | `download` |
| W-254 | Caption | Text under the picture, wrapped to its width | Bubble.qml:63-64 | - |
| W-255 | Video button | Play button and the length with an icon | VisualMedia.qml:137-155 | - |
| W-256 | Video plays in the bubble | A click downloads, then plays in place; a second click while it downloads cancels | VisualMedia.qml:53-61; VisualMedia.qml:163-167 | `download` |
| W-257 | Video bar | On hover and while paused: play or pause, "0:05 / 1:20", seek, sound, open | InlineVideo.qml:90-189 | - |
| W-258 | Video seek | Click or drag on the bar | InlineVideo.qml:181-187 | - |
| W-259 | Video sound | Mute is one setting for all videos in the session | InlineVideo.qml:136-144; Service.qml:601 | - |
| W-260 | Video to the viewer | The "Open" button continues in the viewer from the same position | VisualMedia.qml:119-123; MediaViewer.qml:184-187 | - |
| W-261 | One sound at a time | A video pauses the voice note, and the reverse; a hidden window pauses the video | InlineVideo.qml:33-37; InlineVideo.qml:58-65 | `pause` |
| W-262 | mpv fallback | When the internal player fails, mpv plays the file | VisualMedia.qml:107-112; Service.qml:606 | - |
| W-263 | GIF | "GIF" badge; a click plays it in a silent loop, another click stops it | VisualMedia.qml:145; InlineVideo.qml:78 | `download` |
| W-264 | Round video message | 240 px circle, no bar; a click plays or pauses | VisualMedia.qml:39; VisualMedia.qml:65; InlineVideo.qml:22 | `download` |

## Albums

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-265 | Grouping | 4 or more photos or videos in sequence, same sender, no caption, reply or forward, up to 60 s apart; the unread band cuts it | lib/Model.js:66-81 | - |
| W-266 | Tiles | 2 x 2 squares; the last one shows "+N" when there are more than 4 | Album.qml:29-90 | - |
| W-267 | Tile state | Download, play, spinner or ↻, and the length of a video | Album.qml:92-116 | `download` |
| W-268 | Tile click | Opens the viewer on that item | Album.qml:118-125 | - |
| W-269 | Album menu: Reply | Replies to the first item; not in read-only chats | Bubble.qml:366 | - |
| W-270 | Album menu: Forward | All items | Bubble.qml:367 | `forward` |
| W-271 | Album menu: Star | All items; "Unstar" when all have the star | Bubble.qml:368-370 | `star` |
| W-272 | Album menu: Download | Saves all, with one toast that counts ("Saved 2 of 6 to…", then "6 files saved to…") | Bubble.qml:371; Bubble.qml:388-401 | `download` |
| W-273 | Album menu: Select | Selects all items | Bubble.qml:372 | - |
| W-274 | Album menu: Delete | Selects all items, ready to delete | Bubble.qml:374 | `delete_msgs` |

## Voice notes and audio

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-275 | Voice note layout | Sender photo with a mic, play button, waveform of 44 bars, length, time and ticks | VoiceNote.qml:28-139 | - |
| W-276 | Mic color | Read color when heard (yours, played, or loaded in the player), else accent | VoiceNote.qml:26; VoiceNote.qml:51 | event `status` |
| W-277 | Audio file | Orange circle with headphones; a plain line when there is no waveform | VoiceNote.qml:53-59; VoiceNote.qml:140-148 | - |
| W-278 | Play and pause | Downloads first when needed (spinner, ↻ after a failure) | VoiceNote.qml:83-98; core/Store.qml:380 | `play`, `pause`, `resume` |
| W-279 | Seek | Click or drag on the waveform moves the note that is loaded; on a note not loaded, it starts to play from the beginning | VoiceNote.qml:155-162; core/Store.qml:393-398 | `seek` |
| W-280 | Progress | Played bars in color, a 13 px dot, and the position in place of the length | VoiceNote.qml:127-154; VoiceNote.qml:170 | event `player` |
| W-281 | Speed | While it plays, a pill takes the place of the photo: 1x, 1.5x, 2x | VoiceNote.qml:61-78; core/Store.qml:399 | `speed` |
| W-282 | Next voice note | At the end of a received note, the next message plays when it is a voice note of the same sender; any other message in between stops this | core/Store.qml:788-800 | `play` |
| W-283 | Played receipt | Playing a received voice note sends the "played" receipt | core/Store.qml:380; bridge/player.go:202-218 | `play`, event `status` |
| W-284 | Player stops with its message | When the message that plays is deleted or expires, or the account changes, the audio stops | core/Store.qml:403; core/Store.qml:480; core/Store.qml:514 | `stop` |

## Other message types

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-285 | Document card | Badge with the extension, name (elided in the middle), "3 pages • PDF • 1.2 MB" | DocumentCard.qml:56-106 | - |
| W-286 | Document colors | PDF red, text blue, sheet green, slides orange, archive yellow, others grey | DocumentCard.qml:20-28 | - |
| W-287 | PDF first page | 130 px picture on top when the message has one | DocumentCard.qml:39-54 | event `thumb` |
| W-288 | Document click | Downloads when needed, then opens; types outside the safe list show in the folder with a toast | DocumentCard.qml:34-37; Service.qml:581-593 | `download` |
| W-289 | Document download state | Download icon, spinner, or ↻ | DocumentCard.qml:107-117 | event `media` |
| W-290 | Sticker | 160 px without bubble; downloads by itself | Bubble.qml:509-533 | `download` auto |
| W-291 | Animated sticker | Plays only while the window has the focus | Bubble.qml:521 | - |
| W-292 | Location | The map picture of the message only (no network request), name and address; a click opens the map | Bubble.qml:546-615 | event `message` `x.loc` |
| W-293 | Location without data | "Open map" without picture, "Location unavailable" without coordinates | Bubble.qml:579 | - |
| W-294 | Live location | "Live location" under the map; the position does not move | Bubble.qml:594-603 | - |
| W-295 | Contact card | Photo, name ("Ana and 2 other contacts"), and "Message" when on WhatsApp | Bubble.qml:618-660 | event `message` `x.contacts` |
| W-296 | Contact not on WhatsApp | Shows the first phone number, no click | Bubble.qml:649-658 | - |
| W-297 | Event | Icon, name (struck out when canceled), date and time, place; no answer from here | Bubble.qml:777-798 | event `message` `x.event` |
| W-298 | Call | Icon in a circle, type (voice, video, group), and result: length, Answered, Answered on another device, Missed, No answer, Declined, Ongoing | Bubble.qml:800-845; lib/Labels.js:63-78 | event `message` `x.call` |
| W-299 | Missed call | In red; only missed calls count as unread | Bubble.qml:815-838; lib/Model.js:128-138 | - |
| W-300 | No call from here | The app only shows the call log; it cannot start or answer a call | Bubble.qml:800; bridge/calls.go:25 | - |
| W-301 | Group invite | Photo, group name, "WhatsApp group invite"; the card has no click (cannot join) | Bubble.qml:847-863 | event `message` `x.invite` |
| W-302 | Business card | Title, text, footer, media on top | Bubble.qml:887-915 | event `message` `card` |
| W-303 | Business buttons | Icon by type (link, call, copy, list, reply); only buttons with a URL work | Bubble.qml:916-936 | - |
| W-304 | Deleted message | "You deleted this message" or "This message was deleted", in italics | Bubble.qml:865-884; lib/Labels.js:50 | event `message` |
| W-305 | View once | "View once photo", video or voice message, " · open it on your phone" | Bubble.qml:872-877; lib/Labels.js:51-54 | - |
| W-306 | Waiting for the message | "Waiting for this message. This may take a while." | Bubble.qml:877; lib/Labels.js:55 | - |
| W-307 | Unsupported message | "This message can't be shown here · see it on your phone" | Bubble.qml:877; lib/Labels.js:57 | - |

## Polls

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-308 | Poll bubble | Question, "Select one" or "Select one or more", options | Bubble.qml:694-730 | event `message` `x.poll` |
| W-309 | Option | Round (one) or square (many) box, count, bar with its share of the voters; bar animation 180 ms OutCubic | Bubble.qml:700-747 | - |
| W-310 | Vote with one choice | A click votes and replaces the last vote; a click on yours removes it | Bubble.qml:689-692 | `vote` |
| W-311 | Vote with many choices | A click adds or removes the option | Bubble.qml:684-688 | `vote` |
| W-312 | No vote in read-only chats | Options have no click | Bubble.qml:671; Bubble.qml:750 | - |
| W-313 | View votes | Faint and disabled with 0 votes | Bubble.qml:757-773 | - |
| W-314 | Poll details | Each option, "N votes" and who voted; a click on a person opens the profile | DialogHost.qml:679-734 | - |
| W-315 | No poll creation | The app cannot create a poll | Composer.qml:511-516 | - |

## Group notices

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-316 | Notice chip | Centered chip, no menu | MessageRow.qml:126-129 | event `message` kind `system` |
| W-317 | Notice: group created | "Ana created group "X"" | lib/Labels.js:93 | `group_create` |
| W-318 | Notice: group name | "changed the group name to" | lib/Labels.js:94 | `group_subject` |
| W-319 | Notice: group picture | "changed this group's icon" | lib/Labels.js:95 | `group_icon` |
| W-320 | Notice: group description | "changed the group description" | lib/Labels.js:96 | `group_description` |
| W-321 | Notice: who edits the info | Two texts: only admins, or all members | lib/Labels.js:97-98 | `group_restrict` |
| W-322 | Notice: who sends | Two texts: only admins, or all members | lib/Labels.js:99-100 | `group_announce` |
| W-323 | Notice: member added | "Ana added Beto and Caio" | lib/Labels.js:101 | `group_add` |
| W-324 | Notice: member removed | "Ana removed Beto" | lib/Labels.js:102 | `group_remove` |
| W-325 | Notice: member left | "Beto left" | lib/Labels.js:103 | `group_leave` |
| W-326 | Notice: member joined | "Beto joined using an invite link" | lib/Labels.js:104 | `group_join` |
| W-327 | Notice: admin | "Beto is now an admin" | lib/Labels.js:105 | `group_promote` |
| W-328 | Notice: no longer admin | "Beto is no longer an admin" | lib/Labels.js:106 | `group_demote` |
| W-329 | Notice: new number | "Beto changed their phone number" | lib/Labels.js:107 | `change_number` |
| W-330 | Notice: disappearing messages | On (24 hours, 7 days, 90 days) or off | lib/Labels.js:108-115 | `ephemeral` |
| W-331 | Notice: security code | "Your security code with Ana changed." | lib/Labels.js:116 | `security_code` |
| W-332 | Notice: message pinned | "Ana pinned a message" | lib/Labels.js:117 | `pin` |
| W-333 | Notice: message unpinned | "Ana unpinned a message" | lib/Labels.js:118 | `unpin` |

## Message menu

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-334 | Quick reactions | Row of 👍 ❤️ 😂 😮 😢 🙏; yours is marked; a click on yours removes it | Bubble.qml:320-326; MenuLayer.qml:138-153 | `react` |
| W-335 | More reactions | "+" opens the emoji picker | Bubble.qml:337; MenuLayer.qml:154-161 | `react` |
| W-336 | Message info | Only yours; opens the info in the right panel | Bubble.qml:338 | `msg_info` |
| W-337 | Reply | Not in read-only chats | Bubble.qml:341 | - |
| W-338 | Copy | When there is text | Bubble.qml:343 | - |
| W-339 | Copy image | Photos and stickers already downloaded | Bubble.qml:344; Service.qml:566 | - |
| W-340 | Forward | Not for view once | Bubble.qml:345 | `forward` |
| W-341 | Star | "Unstar" when it has the star | Bubble.qml:346-347 | `star` |
| W-342 | Download | Media, except stickers and view once; saves to Downloads | Bubble.qml:348; Bubble.qml:378-385 | `download` |
| W-343 | Add to favorites | Stickers only | Bubble.qml:349 | `sticker_fav` |
| W-344 | Edit | Your text, or photo or video with a caption, for 15 minutes | Bubble.qml:350-351 | `edit` |
| W-345 | Select | Starts the selection with this message | Bubble.qml:352 | - |
| W-346 | Delete | In red; starts the selection with this message | Bubble.qml:355 | `delete_msgs` |
| W-347 | Messages without actions | Deleted, waiting, unsupported and call have only Copy (when text), Select and Delete | Bubble.qml:46; Bubble.qml:337-355 | - |

## Message box

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-348 | Box | Grows with the text up to 160 px, then scrolls; "Type a message" | Composer.qml:490-571 | - |
| W-349 | Send | Enter or the button; the button is a mic when the box is empty; color change 120 ms | Composer.qml:201-211; Composer.qml:657-690 | `send` |
| W-350 | Enter setting | With "Enter sends" off, Ctrl+Enter sends and Enter breaks the line | Composer.qml:594 | - |
| W-351 | Shift+Enter | Breaks the line | Composer.qml:594 | - |
| W-352 | Text shows at once | The bridge stores the message as pending and sends it back at once; then its ticks move on | core/Store.qml:803-809; core/Store.qml:643 | `send`, event `message` |
| W-353 | Bold | Ctrl+B puts `*` around the selection, or a pair at the cursor | Composer.qml:606; Composer.qml:258-265 | - |
| W-354 | Italic | Ctrl+I, `_` | Composer.qml:607 | - |
| W-355 | Strikethrough | Ctrl+Shift+X, `~` | Composer.qml:608 | - |
| W-356 | Code block | Ctrl+Shift+M, three backticks | Composer.qml:609 | - |
| W-357 | Inline code | Ctrl+Shift+C, one backtick | Composer.qml:610 | - |
| W-358 | Draft per chat | Saved 700 ms after the last key, for each account and chat; it survives a restart | Composer.qml:39-67; Service.qml:94-125 | - |
| W-359 | Typing state | "composing" at most each 3 s; "paused" after 4 s without keys, on send, or when the box is empty | Composer.qml:69-84 | `typing` |
| W-360 | Reply bar | The quote over the box, with ✕; Esc removes it | Composer.qml:467-487; Composer.qml:600 | `send` reply |
| W-361 | Reply ends with the chat | A change of chat removes the reply | Conversation.qml:95 | - |
| W-362 | Edit the last message | ↑ in an empty box opens the editor for your last message, when it is text and below 15 minutes | Composer.qml:245-256; Composer.qml:603 | `edit` |
| W-363 | Esc order in the box | Emoji strip, mention list, emoji panel, reply, then the window | Composer.qml:584; Composer.qml:597-601 | - |
| W-364 | Read-only chat | A text takes the place of the box: only admins, only WhatsApp, you left, or cannot send | Conversation.qml:286-303; lib/Labels.js:128-131 | event `chats` `ro` |
| W-365 | Focus | The box gets the focus when a chat opens and after a dialog closes | ChatsView.qml:277-284; Composer.qml:239-240 | - |

## Mentions

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-366 | Mention list | "@" in a group opens the members over the box: photo, name, number; 6.5 rows, then scroll | Composer.qml:112-118; Composer.qml:358-396 | `profile` |
| W-367 | Mention filter | By name without accents, or by number | Composer.qml:99-108 | - |
| W-368 | Mention everyone | First row "everyone" ("todos"), sent as "@all" | Composer.qml:98; Composer.qml:106; Composer.qml:128 | `send` |
| W-369 | Mention keys | ↑ and ↓ go around, Enter or Tab picks, Esc closes | Composer.qml:586-593; Composer.qml:598 | - |
| W-370 | Mention sent as number | "@Name" in the box becomes "@number" in the message | Composer.qml:132-137 | `send` |

## Emoji by name

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-371 | Emoji strip | ":" and 2 or more letters show up to 40 emoji over the box; the search goes on after one space | Composer.qml:139-161; lib/Emoji.js:157 | - |
| W-372 | Strip keys | ← and → move, Enter or Tab picks, Esc closes until the next ":" | Composer.qml:575-585 | - |
| W-373 | Strip mouse | Hover marks, a click picks; a thin bar shows that there are more | Composer.qml:756-774 | - |

## Link preview before sending

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-374 | Offer | The first http or https link shows "Show link preview · site" after 500 ms; the site is not contacted before the click | Composer.qml:173-198; Composer.qml:410-434 | - |
| W-375 | Load | A click asks for the page: "Loading link preview…" | Composer.qml:443-458 | `link_preview` |
| W-376 | Ready | The card shows over the box and goes with the message | Composer.qml:435-442; Composer.qml:205-207 | event `link_preview`; `send` preview |
| W-377 | Remove | ✕ "Remove preview"; the link is then sent without a preview | Composer.qml:459-465 | - |

## Attachments

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-378 | Attach button | "+" opens the menu; tip "Attach" | Composer.qml:507-517 | - |
| W-379 | Attach: Document | Any file, sent as a document | Composer.qml:512; Composer.qml:280-290 | `send_file` document |
| W-380 | Attach: Photos & videos | Chooser with a filter for pictures and videos | Composer.qml:513 | `send_file` image, video |
| W-381 | Attach: Audio | Chooser with a filter for audio, sent as audio | Composer.qml:514 | `send_file` audio |
| W-382 | Attach: Paste from clipboard | Same as Ctrl+V | Composer.qml:515 | - |
| W-383 | Paste | Ctrl+V or Shift+Insert: a picture or files go to the preview, text goes to the box | Composer.qml:267-278; Composer.qml:605; Service.qml:657 | - |
| W-384 | Paste for another chat dropped | When the chat changes during the paste, the content is dropped and the temp file removed | Composer.qml:272 | - |
| W-385 | Drop files | "Drop files here" over the conversation; then the preview; not in read-only chats | Conversation.qml:363-389 | - |
| W-386 | Send preview | Picture, or icon and name for the others; "Sent as a document" for documents | DialogHost.qml:305-366 | - |
| W-387 | Preview title | File name, or "N files" | DialogHost.qml:318 | - |
| W-388 | File strip | With 2 or more files; a click shows that file | DialogHost.qml:367-387 | - |
| W-389 | Caption | "Add a caption"; starts with the text of the box; goes with the last file; grows to 120 px; not for audio | DialogHost.qml:391-439; DialogHost.qml:320-329 | `send_file` caption |
| W-390 | Caption keys | Enter sends, Shift+Enter breaks the line (inverse with "Enter sends" off) | DialogHost.qml:432-435 | - |
| W-391 | Paste in the preview | Ctrl+V adds more files or pictures to the list | DialogHost.qml:330-340 | - |
| W-392 | Reply with files | The reply goes with the first file | DialogHost.qml:325 | `send_file` reply |
| W-393 | Send | Files go one by one, each as its kind; temp files are deleted after | DialogHost.qml:320-329 | `send_file` temp |
| W-394 | GIF file sent as video | A `.gif` goes as video | lib/Util.js:204 | `send_file` video |

## Voice recording

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-395 | Start | Mic button when the box is empty; records with ffmpeg (Opus 32 kb/s, mono) from the default microphone | Composer.qml:321-334 | - |
| W-396 | Recorder | Red dot that pulses (600 ms each way), time and "Recording…" | Composer.qml:615-655 | - |
| W-397 | Recording state for others | "recording audio…" sent at the start and each 5 s | Composer.qml:320; Composer.qml:333 | `typing` recording |
| W-398 | Discard | Red bin; deletes the file | Composer.qml:622-627 | - |
| W-399 | Send | Send button; notes below 0.7 s are dropped; the reply goes with it | Composer.qml:306-316; Composer.qml:337-343 | `send_file` ptt |
| W-400 | Leave the chat | A change of chat discards the recording | Composer.qml:42 | - |

## Emoji and sticker panel

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-401 | Panel | Over the box, up to 380 px or half of the conversation; the button becomes a keyboard | Composer.qml:345-356; Composer.qml:518-523 | - |
| W-402 | Tab: Emoji | Default tab | EmojiPanel.qml:50 | - |
| W-403 | Tab: Stickers | Loads the stickers when opened | EmojiPanel.qml:50-56 | `stickers` |
| W-404 | Emoji search | In both languages, by score; Enter picks the first; "No emoji found" | EmojiPanel.qml:68-76; EmojiPanel.qml:167-192; lib/Emoji.js:129 | - |
| W-405 | Recent emoji | First group, last 32, starts with 8 defaults | EmojiPanel.qml:24-29 | - |
| W-406 | Groups | 9 groups with a bar of icons; a click jumps to the group, and the bar follows the scroll | EmojiPanel.qml:78-128 | - |
| W-407 | Pick an emoji | Goes in at the cursor; the panel stays open | Composer.qml:354; Composer.qml:32-37 | - |
| W-408 | Skin tones | The data has skin tone variants, but no screen uses them: there is no skin tone selector | lib/Emoji.js:33 | - |
| W-409 | Stickers grid | Favorites and recent ones; a heart on favorites; animation on hover only | EmojiPanel.qml:196-225 | event `stickers` |
| W-410 | Send a sticker | A click sends it (with the reply) and closes the panel | Composer.qml:355 | `send_sticker` |
| W-411 | No stickers | Spinner, then "Stickers you receive and favorite show up here" | EmojiPanel.qml:227-240 | - |

## Media viewer

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-412 | Open | Over the whole window, background at 97%; stops the video in the bubble | MediaViewer.qml:12-37 | `download` |
| W-413 | Author and time | Photo, name ("You" for yours), "Today at 14:05" | MediaViewer.qml:79-106 | - |
| W-414 | Previous and next | Side buttons, ← and →, or the wheel, through the loaded photos, videos and GIFs of the chat | MediaViewer.qml:56-72; MediaViewer.qml:215-234 | - |
| W-415 | Picture | Fit to the window; the thumbnail at 0.6 and a spinner while it loads; no zoom | MediaViewer.qml:144-173 | event `media` |
| W-416 | Video | Plays in the viewer with a larger bar; Space plays or pauses | MediaViewer.qml:174-191; MediaViewer.qml:70 | `download` |
| W-417 | Caption | Up to 4 lines, centered | MediaViewer.qml:236-252 | - |
| W-418 | Strip | Thumbnails at the bottom, the current one in the center with an accent border | MediaViewer.qml:254-297 | - |
| W-419 | Viewer: Star | Adds or removes the star; not for profile photos | MediaViewer.qml:112-117 | `star` |
| W-420 | Viewer: Forward | Closes the viewer and opens the forward dialog | MediaViewer.qml:118-123 | `forward` |
| W-421 | Viewer: Download | Saves to Downloads | MediaViewer.qml:124-132 | `download` |
| W-422 | Viewer: Open with… | Opens in the default app; only when the file is here | MediaViewer.qml:133-138 | - |
| W-423 | Viewer: Close | ✕, Esc or a click outside the picture | MediaViewer.qml:139; MediaViewer.qml:67-72 | - |
| W-424 | Closes when the message goes | Deleted or expired message, or a change of account | MediaViewer.qml:20-33 | event `removed` |

## Info panel: contact and group

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-425 | Open | Right panel for the open chat, or for a person clicked in it | InfoPanel.qml:16-32; AppWindow.qml:95-100 | `profile` |
| W-426 | Large photo | 200 px; a click opens it in the viewer; toast "No profile photo" or "Loading the photo…" | InfoPanel.qml:159-176 | event `photo` |
| W-427 | Name and number | Name, number when different, and "~name" that the person set | InfoPanel.qml:178-211 | event `profile` |
| W-428 | Member count | "Group · N members" | InfoPanel.qml:195 | event `profile` |
| W-429 | Load state | "Loading…" or "Didn't load: reason" in red | InfoPanel.qml:232-243 | event `profile` `error` |
| W-430 | Info: Message | Button only for a person who is not the open chat | InfoPanel.qml:249-254 | `history` |
| W-431 | Info: Search | Button; goes to the search view | InfoPanel.qml:255-259 | - |
| W-432 | About | The person's text, with links; can be selected | InfoPanel.qml:402-425 | event `profile` |
| W-433 | Group description | With links, or "No description" | InfoPanel.qml:264-294 | event `profile` |
| W-434 | Group creation | "Created by Ana on 10/3/2026 at 14:05" | InfoPanel.qml:295-305 | event `profile` |
| W-435 | Info: Media, links and docs | Row with the total; opens the media view | InfoPanel.qml:428-434 | `media_list` |
| W-436 | Info: Starred messages | Row with the count; opens the starred drawer with all chats | InfoPanel.qml:435-441 | `starred` |
| W-437 | Info: Mute 8 hours | Menu of the mute row | InfoPanel.qml:451 | `chat_action` mute |
| W-438 | Info: Mute 1 week | Menu of the mute row | InfoPanel.qml:452 | `chat_action` mute |
| W-439 | Info: Mute always | Menu of the mute row | InfoPanel.qml:453 | `chat_action` mute |
| W-440 | Info: Unmute | The row reads "Unmute notifications" when muted | InfoPanel.qml:447-449 | `chat_action` unmute |
| W-441 | Info: Encryption | Toast "Messages are end-to-end encrypted." | InfoPanel.qml:457-462 | - |
| W-442 | Members | All of them, you first, then the admins; photo, name, number or "~name", "Group admin" badge | InfoPanel.qml:465-495 | event `profile` `members` |
| W-443 | Click on a member | Opens a chat with them; nothing for you | InfoPanel.qml:492 | `history` |
| W-444 | Groups in common | "N groups in common"; a click opens the group | InfoPanel.qml:498-523 | event `profile` `common` |
| W-445 | Info: Clear chat | In red; confirmation | InfoPanel.qml:526 | `chat_action` clear |
| W-446 | Info: Delete chat | In red; confirmation | InfoPanel.qml:527 | `chat_action` delete |
| W-447 | No group administration | The app cannot create, leave or edit a group, or block a contact | InfoPanel.qml:426-527 | - |

## Info panel: business

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-448 | Category | Under the name | InfoPanel.qml:212-223 | event `profile` `category` |
| W-449 | Open or closed | "Open until 17:00" or "Closed, opens tomorrow at 08:00", in the business time zone | InfoPanel.qml:224-231; lib/Hours.js:36 | event `profile` `hours`, `tz` |
| W-450 | Business description | Under "Business account" | InfoPanel.qml:322-323 | event `profile` |
| W-451 | Hours of the week | A click opens or closes the 7 days; today in medium weight; "Open 24 hours", "By appointment only", "Closed" | InfoPanel.qml:324-361; lib/Hours.js:23 | - |
| W-452 | Address | A click opens the map; "Open in Google Maps" | InfoPanel.qml:362-390 | event `profile` `maps` |
| W-453 | E-mail | Opens the mail app, after a check of the address | InfoPanel.qml:391; Service.qml:574 | - |
| W-454 | Sites | Each one opens in the browser | InfoPanel.qml:393-397 | - |
| W-455 | Business without data | "This is a business account." | InfoPanel.qml:398 | - |

## Info panel: search in the chat

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-456 | Search | Field with the focus; asks 250 ms after the last key | InfoPanel.qml:533-547 | `search` with `chat` |
| W-457 | Results | Time, author in groups, one line; a click goes to the message | InfoPanel.qml:548-577 | event `search` |
| W-458 | Empty and no results | "Search for messages with Ana." and "No messages found" | InfoPanel.qml:578-589 | - |
| W-459 | Esc in the search | Goes back to the info | InfoPanel.qml:544 | - |

## Info panel: media, links and docs

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-460 | Tab: Media | Grid with 3 columns; a photo opens the viewer, a video opens in mpv | InfoPanel.qml:611-650 | `media_list` media |
| W-461 | Tab: Docs | List of document cards | InfoPanel.qml:651-664 | `media_list` docs |
| W-462 | Tab: Links | The link and 2 lines of the text; a click opens it | InfoPanel.qml:665-675 | `media_list` links |
| W-463 | Media states | Spinner, then "No media", "No documents" or "No links" | InfoPanel.qml:678-687 | event `media_list` |
| W-464 | Media back button | The arrow goes back to the info | InfoPanel.qml:43-45 | - |

## Message info

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-465 | Message copy | Your bubble on the chat background, without actions; ticks stay current | InfoPanel.qml:792-812 | `msg_info` |
| W-466 | Chat of two | Played (voice notes), Read and Delivered with "Today at 19:20", or "—" | InfoPanel.qml:842-850 | event `msg_info` |
| W-467 | Group: Played by | Voice notes only; who and when, and "N remaining" | InfoPanel.qml:818-826 | event `msg_info` |
| W-468 | Group: Read by | Who and when, and "N remaining" | InfoPanel.qml:827-833 | event `msg_info` |
| W-469 | Group: Delivered to | Who has it but did not read it, and "N remaining"; hidden when all read it | InfoPanel.qml:834-839 | event `msg_info` |
| W-470 | Live update | Asks again when a new receipt arrives | InfoPanel.qml:779-782 | event `status` |

## Account menu

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-471 | Card | Opens beside the rail from your photo; closes with a click outside, the wheel, Esc or Alt+S | AccountMenu.qml:132-163; AccountMenu.qml:195-201 | - |
| W-472 | You | Photo, name and state: connecting, "syncing N%", "notifications paused until…", connected; a click opens the profile | AccountMenu.qml:29-34; AccountMenu.qml:209-270 | - |
| W-473 | Notifications | Submenu on hover, click, → or Enter; bell off while paused | AccountMenu.qml:47; AccountMenu.qml:369-452 | - |
| W-474 | Pause: 30 minutes | With a toast of the end time | AccountMenu.qml:80; AccountMenu.qml:92-97 | - |
| W-475 | Pause: 1 hour | Same | AccountMenu.qml:81 | - |
| W-476 | Pause: 2 hours | Same | AccountMenu.qml:82 | - |
| W-477 | Pause: Until tomorrow | 9 AM; the hint shows the time | AccountMenu.qml:83; lib/Bar.js:80 | - |
| W-478 | Pause: Until next week | Next Monday, 9 AM | AccountMenu.qml:85; lib/Bar.js:86 | - |
| W-479 | Resume notifications | Only while paused, with "Paused until…"; toast "Notifications resumed" | AccountMenu.qml:73-78 | - |
| W-480 | Account: Profile | Hint Ctrl+Alt+P | AccountMenu.qml:49 | - |
| W-481 | Account: Settings | Hint Ctrl+, | AccountMenu.qml:50 | - |
| W-482 | Account: Keyboard shortcuts | Hint Ctrl+/ | AccountMenu.qml:51 | - |
| W-483 | Account: Check for updates | The menu stays open: "Checking for updates…" | AccountMenu.qml:54-58 | - |
| W-484 | Account: Update to X | Green, only when available; the way to update when Omarchy cannot do it | AccountMenu.qml:60-64 | - |
| W-485 | Account: About | "About Omawhats" | AccountMenu.qml:65 | - |
| W-486 | Account: Log out | In red; confirmation | AccountMenu.qml:66 | `logout` |
| W-487 | Account menu keys | ↑ ↓, Tab, J K, H L, ← →, Enter, Space, Esc | AccountMenu.qml:130-155 | - |

## Profile and about dialogs

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-488 | Your photo | 72 px; a click opens a menu; a veil with "…" while it changes | DialogHost.qml:896-935 | `avatar` |
| W-489 | Photo: View | Only with a photo; opens the viewer | DialogHost.qml:921-925 | - |
| W-490 | Photo: Upload | File chooser for one picture; toast "Profile photo changed" | DialogHost.qml:926-929; core/Store.qml:548 | `set_photo` |
| W-491 | Photo: Remove | Only with a photo; confirmation; toast "Profile photo removed" | DialogHost.qml:930; DialogHost.qml:171-172 | `set_photo` empty |
| W-492 | Your name | Pencil, up to 25 characters with a counter; Enter or ✓ saves, Esc cancels, a click outside saves | DialogHost.qml:950-960; DialogHost.qml:763-878 | `set_name` |
| W-493 | Business name | Business accounts: "Business name", read only | DialogHost.qml:940-955 | - |
| W-494 | Your number | A click copies it; toast "Number copied" | DialogHost.qml:961-978 | - |
| W-495 | Your about | Up to 139 characters, many lines; same edit keys; "Loading…" and "Didn't load" states | DialogHost.qml:981-997 | `set_about` |
| W-496 | Undo on error | Name and about change at once and go back when the server refuses | core/Store.qml:324-340 | event `error` |
| W-497 | About Omawhats | Logo, version, repository link, note that it is not official | DialogHost.qml:1003-1079 | - |
| W-498 | Update in About | Green text when there is a new version; a click updates | DialogHost.qml:1042-1056 | - |
| W-499 | About: Keyboard shortcuts | Button; opens the list | DialogHost.qml:1084 | - |

## Other dialogs

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-500 | Dialog frame | Window dimmed, 20 px radius; closes with Esc or a click outside | DialogHost.qml:62-68; DialogHost.qml:100-132 | - |
| W-501 | Log out | "Log out?" Cancel or Log out | DialogHost.qml:169 | `logout` |
| W-502 | Clear chat | Confirmation; messages leave your devices only | DialogHost.qml:173 | `chat_action` clear |
| W-503 | Delete chat | Confirmation; closes the chat when it is open | DialogHost.qml:175 | `chat_action` delete |
| W-504 | Delete for everyone | Only when all are yours, sent, below 48 hours, not deleted and not calls | DialogHost.qml:201; DialogHost.qml:209-214 | `delete_msgs` everyone |
| W-505 | Delete for me | Always there | DialogHost.qml:215-219 | `delete_msgs` |
| W-506 | Forward: list | Chats that accept messages, up to 200, with a line under the name (group members, up to 30, or the About); search by name | DialogHost.qml:230-266 | `chat_subs` |
| W-507 | Forward: choose | Checkboxes for many chats; their names at the bottom | DialogHost.qml:262-280 | - |
| W-508 | Forward: send | Disabled with no chat; ends the selection mode | DialogHost.qml:281-299 | `forward` |
| W-509 | Edit message | Live bubble with what you type, field, emoji, ✓; Enter saves; no change or empty only closes | DialogHost.qml:452-610 | `edit` |
| W-510 | Reactions: list | "N reactions", chips by emoji with count (a click filters), then the people | DialogHost.qml:612-674 | - |
| W-511 | Reactions: remove yours | A click on your row ("Click to remove") | DialogHost.qml:667-672 | `react` empty |
| W-512 | Reactions: open a person | A click opens the profile | DialogHost.qml:672 | `profile` |
| W-513 | Reactions: add | Button that opens the emoji picker | DialogHost.qml:638-651 | `react` |
| W-514 | Emoji picker | 420 x 440 px, emoji only | DialogHost.qml:736-756 | - |
| W-515 | Shortcut list | 22 shortcuts in 2 columns | DialogHost.qml:1091-1145 | - |
| W-516 | Dialog closes with its message | When the message is deleted or expires, the dialog closes and drops the edit | DialogHost.qml:27-33 | event `removed` |

## Settings

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-517 | Your card | Photo, name and number; a click opens the profile | SettingsView.qml:115-139 | - |
| W-518 | Read receipts | `readReceipts`, on. Off: no blue ticks for what you read here | SettingsView.qml:143-148 | `read` quiet |
| W-519 | Enter sends the message | `enterSends`, on | SettingsView.qml:151-156 | - |
| W-520 | Chat doodles | `doodle`, on | SettingsView.qml:157-162 | - |
| W-521 | Download photos automatically | `autoPhotos`, on | SettingsView.qml:163-167 | `download` auto |
| W-522 | Theme font | `font`, "theme". Off: the system sans-serif | SettingsView.qml:168-173 | - |
| W-523 | Zoom | `zoom`, 100%; menu 80, 90, 100, 110, 125, 150% | SettingsView.qml:174-182 | - |
| W-524 | Message notifications | `notifications`, on; the same key as the bar widget | SettingsView.qml:185-189 | - |
| W-525 | Show previews | `notificationPreview`, on; `notificationText` in the bar widget | SettingsView.qml:190-195 | - |
| W-526 | Reactions | `reactionNotifications`, on | SettingsView.qml:196-201 | - |
| W-527 | Sounds | `sound`, off | SettingsView.qml:202-206 | - |
| W-528 | Pause: 30 minutes | Menu of "Pause notifications" | SettingsView.qml:215 | - |
| W-529 | Pause: 1 hour | Menu of "Pause notifications" | SettingsView.qml:216 | - |
| W-530 | Pause: 2 hours | Menu of "Pause notifications" | SettingsView.qml:217 | - |
| W-531 | Pause: Until tomorrow | Menu of "Pause notifications" | SettingsView.qml:218 | - |
| W-532 | Resume notifications | While paused, with "until 14:30" | SettingsView.qml:209-213 | - |
| W-533 | Language | `lang`: Português (Brasil) or English | SettingsView.qml:224-233 | - |
| W-534 | Clock | `clock`: a click changes 24h and 12h | SettingsView.qml:234-239 | - |
| W-535 | Check for updates | `updateCheck`, on | SettingsView.qml:242-247 | - |
| W-536 | Check now | Shows the version; becomes Update, Updating or Restart | SettingsView.qml:248-258 | - |
| W-537 | Keyboard shortcuts | Opens the list | SettingsView.qml:259-263 | - |
| W-538 | Linked device | "connected" or "offline"; no action | SettingsView.qml:264-269 | - |
| W-539 | Log out | In red; confirmation | SettingsView.qml:270-275 | `logout` |
| W-540 | Sound file | `soundFile` in settings.json only (no UI); default is the freedesktop sound | Service.qml:548 | - |
| W-541 | Settings file | `settings.json`, saved 600 ms after a change and at exit | Service.qml:92; Service.qml:711 | - |

## Keyboard shortcuts

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-542 | Ctrl+K, Ctrl+Alt+/ | Focus the search | Shortcuts.qml:27 | - |
| W-543 | Ctrl+N, Ctrl+Alt+N | New chat | Shortcuts.qml:28 | `contacts` |
| W-544 | Alt+↓, Ctrl+Tab, Ctrl+Alt+Shift+] | Next chat in the list, archived ones aside; stops at the end | Shortcuts.qml:29 | `history` |
| W-545 | Alt+↑, Ctrl+Shift+Tab, Ctrl+Alt+Shift+[ | Previous chat | Shortcuts.qml:30 | `history` |
| W-546 | Ctrl+Alt+E | Archive or unarchive the open chat | Shortcuts.qml:31 | `chat_action` archive, unarchive |
| W-547 | Ctrl+Alt+Shift+M | Mute (always) or unmute the open chat | Shortcuts.qml:32 | `chat_action` mute, unmute |
| W-548 | Ctrl+Alt+Shift+U | Mark the open chat as unread or read | Shortcuts.qml:33 | `chat_action` unread, read |
| W-549 | Ctrl+Alt+Shift+P | Pin or unpin the open chat | Shortcuts.qml:34 | `chat_action` pin, unpin |
| W-550 | Ctrl+Alt+Backspace | Delete chat dialog | Shortcuts.qml:35 | `chat_action` delete |
| W-551 | Ctrl+Alt+Shift+F | Search in the open chat | Shortcuts.qml:36 | `search` |
| W-552 | Ctrl+Alt+I | Open or close the info panel | Shortcuts.qml:37 | `profile` |
| W-553 | Ctrl+, and Ctrl+Alt+, | Settings | Shortcuts.qml:38 | - |
| W-554 | Ctrl+Alt+P | Profile dialog | Shortcuts.qml:39 | `profile` |
| W-555 | Alt+S | Account menu | Shortcuts.qml:41 | - |
| W-556 | Ctrl+=, Ctrl++ | Zoom +10%, up to 180% | Shortcuts.qml:42 | - |
| W-557 | Ctrl+- | Zoom -10%, down to 70% | Shortcuts.qml:43 | - |
| W-558 | Ctrl+0 | Zoom 100% | Shortcuts.qml:44 | - |
| W-559 | Ctrl+W | Hide the window; the app keeps running | Shortcuts.qml:45 | - |
| W-560 | Ctrl+/ | Shortcut list | Shortcuts.qml:46 | - |

## Menus and shared controls

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-561 | Menu card | 180 to 420 px wide, 14 px radius, soft shadow, kept 6 px inside the window | MenuLayer.qml:38-48; MenuLayer.qml:74-100 | - |
| W-562 | Submenu | Opens on hover, beside its row; a click on that row does nothing | MenuLayer.qml:221-227 | - |
| W-563 | Menu keys | ↑ ↓ skip titles and disabled rows, Enter runs, Esc closes | MenuLayer.qml:50-63 | - |
| W-564 | Close a menu | A click outside or the wheel | MenuLayer.qml:65-70 | - |
| W-565 | Menu row states | Danger in red, check mark, shortcut hint, disabled at 0.45 | MenuLayer.qml:164-229 | - |
| W-566 | Tooltip | After 550 ms of hover, below, above or at the right | Tip.qml:6-38 | - |
| W-567 | Round icon button | 40 px; hover, pressed and active colors, 90 ms; disabled at 0.4 | IconButton.qml:6-49 | - |
| W-568 | Icons | WhatsApp's icon set as SVG, in any color | Icon.qml:5; lib/Icons.js:1 | - |
| W-569 | Scrollbar | 6 px, shown on scroll or hover, fade 200 ms | ThinScroll.qml:6-19 | - |
| W-570 | Single-line field | Pasted lines become one; maximum length kept; does not read the clipboard before a paste | LineEdit.qml:3-22 | - |
| W-571 | Chip | Selected and hover styles, a count, an emoji mode | Chip.qml:1 | - |
| W-572 | Person row | Photo, name, sub-line, badge or checkbox, hover, keyboard mark | PersonRow.qml:6-107 | - |
| W-573 | Drawers | New chat, archived, starred and settings slide in from the left, 180 ms OutCubic | SidePanel.qml:34 | - |
| W-574 | Drawer header | Back arrow and title | SubHeader.qml:1 | - |
| W-575 | Rounded clip | Rounded corners for media; a square clip on the software renderer | Clip.qml:4-51 | - |

## Desktop notifications

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-576 | When a message notifies | Not yours, new (not older than 5 s before the start), chat not muted, notifications on and not paused, and the chat not on screen with the focus | Service.qml:485-515 | event `message`; `notify` |
| W-577 | No duplicates | The last 200 message ids are kept | Service.qml:493 | - |
| W-578 | Title and text | "Ana · Group" or the chat name; the text with an emoji for its kind | Service.qml:504-524 | `notify` |
| W-579 | Preview off | Only "New message" | Service.qml:522-523 | `notify` |
| W-580 | Reaction notification | "Ana reacted ❤️ to: "text"" (80 characters) or "New reaction"; own setting | Service.qml:526-536 | event `reaction`; `notify` |
| W-581 | Notification picture | The chat photo, else the app icon | Service.qml:542-544 | `notify` icon |
| W-582 | Click on the notification | Opens the window at that message | Service.qml:543; Service.qml:447 | `notify` exec |
| W-583 | Sound | Off by default; at most one each 1.5 s | Service.qml:546-549 | - |
| W-584 | Pause | Stops notifications and hides the bar badges until the time ends; survives a restart | Service.qml:146-151 | - |

## Window, scratchpad and IPC

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-585 | Toggle | Closed: opens. Focused in the scratchpad mode: hides to the special workspace. Hidden: shows. Else: raises | Service.qml:209 | - |
| W-586 | Open in the current workspace | The window goes to the active workspace and gets the focus | Service.qml:199; Service.qml:347 | - |
| W-587 | Park | The window goes to `special:<name>` and stays loaded | Service.qml:340 | - |
| W-588 | Launch in the background | Opens in the special workspace without a flash, by a one-time window rule | Service.qml:216-338 | - |
| W-589 | Focus goes back | After the window hides, the last window gets the focus | Service.qml:384-407 | - |
| W-590 | Close button | Closes the window; the app keeps running for notifications | Service.qml:207 | - |
| W-591 | Window icon tag | The window gets the tag `+icon:<path>` for the Omarchy bar | Service.qml:437 | - |
| W-592 | Workspace name check | Letters, digits, `_` and `-`, up to 32; else `scratchpad` | Service.qml:182-185 | - |
| W-593 | IPC toggle | `omarchy-shell omawhats toggle` | Service.qml:716 | - |
| W-594 | IPC show | Shows the window | Service.qml:717 | - |
| W-595 | IPC hide | Hides the window | Service.qml:718 | - |
| W-596 | IPC open | `open <chat>` | Service.qml:719 | - |
| W-597 | IPC openAt | `openAt <chat> <message>` | Service.qml:720 | - |
| W-598 | IPC quit | Stops the app | Service.qml:721 | - |
| W-599 | IPC pause | `pause <minutes>` | Service.qml:722 | - |
| W-600 | IPC resume | Resumes the notifications | Service.qml:723 | - |
| W-601 | IPC status | Prints the state | Service.qml:724 | - |
| W-602 | Open at start by variable | `OMAWHATS_OPEN=1` opens the window when the shell starts | Service.qml:158; Service.qml:168 | - |

## Files and system

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-603 | Save to Downloads | In the XDG Downloads folder; safe name; " (2)" when the name exists; toast "Saved to ~/…" | Service.qml:618-651 | - |
| W-604 | Open a file | Only extensions of a safe list open; the others show in the file manager | Service.qml:581-594 | - |
| W-605 | Open links | Only http, https, mailto and tel | Service.qml:569 | - |
| W-606 | Copy | By `wl-copy`; the text goes by stdin | Service.qml:555 | - |
| W-607 | Temporary files | Pasted pictures and voice notes older than 1 day are deleted at start | Service.qml:706 | - |

## Bar widget

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-608 | Badge: direct | Red (`directColor`), bottom right: messages of direct chats | Widget.qml:154; Widget.qml:582-592 | - |
| W-609 | Badge: groups | Blue (`groupColor`), top right: messages of groups | Widget.qml:155; Widget.qml:582-592 | - |
| W-610 | Badge count | Counts messages; a marked chat counts 1; muted and archived aside; "99+" above 99 | Widget.qml:144-151; core/Store.qml:73-91 | event `chats` |
| W-611 | Bar tooltip | "click to open", "click to link your phone", "N waiting", "(notifications paused)", ", hidden"; not shown when the hover card is available | Widget.qml:402-410; Widget.qml:424 | - |
| W-612 | Left click | Shows or hides the window | Widget.qml:425-434 | - |
| W-613 | Middle click | Quits, when `middleClickCloses` is on | Widget.qml:425-434 | - |
| W-614 | Right click | Opens the menu | Widget.qml:425-434 | - |
| W-615 | Dimmed icon | Not linked; or not running with `dimWhenClosed`; or paused with `mutedIndicator` Dim | Widget.qml:422-423 | - |
| W-616 | Icon tint when unread | With `tintWhenUnread`, red when a direct chat waits, blue when only groups do | Widget.qml:136-138 | - |
| W-617 | Icon color change | 160 ms | Widget.qml:463-465 | - |

## Bar hover card

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-618 | Open and close | Opens after 350 ms of hover, closes 250 ms after the pointer leaves; 400 px wide | Widget.qml:308-309 | `unread` |
| W-619 | Not linked | "WhatsApp is not linked" and how to scan the code | Widget.qml:637-651 | - |
| W-620 | Card header | "WhatsApp · N waiting", " · connecting…" | Widget.qml:685-686 | - |
| W-621 | Update line | "Version X available · Update", or "installed · Restart" | Widget.qml:696-732 | - |
| W-622 | Pause line | "Notifications paused until 14:30" and Resume | Widget.qml:738-771 | - |
| W-623 | Row | Person or group icon, name, count, relative time | Widget.qml:354-389; Widget.qml:811 | event `unread` |
| W-624 | Row messages | Last unread ones, oldest first, 2 lines each; author in bold in groups, only where it changes | Widget.qml:354-389; Widget.qml:928 | event `unread` |
| W-625 | Card: left click | Opens the chat at the newest message | Widget.qml:957; Widget.qml:163 | - |
| W-626 | Card: middle click | Marks as read; check 180 ms OutBack, pause 110, slide 40 px 190 InCubic, fold 150 InOutQuad | Widget.qml:823-828; Widget.qml:177-203 | `chat_action` read |
| W-627 | More chats | "+N more chats" past the limit | Widget.qml:968-970 | - |
| W-628 | Muted chats | "+N muted chats unread" | Widget.qml:979-982 | - |
| W-629 | Nothing unread | "No unread messages", or "Nothing that notifies you" when only muted chats have unread | Widget.qml:782-784 | - |

## Bar menu

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-630 | Bar menu: Open, Show, Hide or Focus WhatsApp | Label by the window state | Widget.qml:1142-1151 | - |
| W-631 | Bar menu: Update to X | Only with an update; disabled while it runs | Widget.qml:1153-1161 | - |
| W-632 | Bar menu: Launch on Login | Toggles `autoStart` | Widget.qml:1168 | - |
| W-633 | Bar menu: Launch in Foreground | Toggles `launchForeground` | Widget.qml:1178 | - |
| W-634 | Bar menu: Open in Scratchpad | Toggles `openInSpecial` | Widget.qml:1188 | - |
| W-635 | Bar menu: Group notifications | Toggles `badgeLayout` Combined and Split | Widget.qml:1198 | - |
| W-636 | Bar menu: Desktop notifications | Toggles `notifications` | Widget.qml:1208 | - |
| W-637 | Bar menu: Resume notifications | Only while paused | Widget.qml:1221 | - |
| W-638 | Bar menu: 30 minutes | Under "Pause notifications" | Widget.qml:1229-1243 | - |
| W-639 | Bar menu: 1 hour | Under "Pause notifications" | Widget.qml:1243 | - |
| W-640 | Bar menu: 2 hours | Under "Pause notifications" | Widget.qml:1243 | - |
| W-641 | Bar menu: Until tomorrow | 9 AM | Widget.qml:1243 | - |
| W-642 | Bar menu: Until a date and time… | Opens the picker | Widget.qml:1253 | - |
| W-643 | Pause picker | Day (0 to 30), hour, minute (step 15) with arrows or the wheel; starts at the hour after the next | Widget.qml:1262-1298; Widget.qml:225-243 | - |
| W-644 | Pause picker button | "Pause until Tue 08:00", or "Pick a time in the future" | Widget.qml:1305 | - |
| W-645 | Bar menu: Quit WhatsApp | Only while it runs | Widget.qml:1314 | - |

## Bar settings (manifest)

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-646 | `iconStyle` | Mono (default), Outline, Color or Glyph | manifest.json:59; Widget.qml:437-531 | - |
| W-647 | `glyph` | Character for the Glyph style; default 󰖣 | manifest.json:72 | - |
| W-648 | `glyphSize` | 0 (auto) to 32; default 0 | manifest.json:79 | - |
| W-649 | `glyphOffsetY` | -6 to 6, step 0.5; default -0.5 | manifest.json:89 | - |
| W-650 | `badge` | Count (default), Dot or None | manifest.json:99 | - |
| W-651 | `badgeLayout` | Split (default) or Combined | manifest.json:111 | - |
| W-652 | `directColor` | Default #b65f4e; empty: the theme's urgent color | manifest.json:122 | - |
| W-653 | `groupColor` | Default #467996; empty: the direct color | manifest.json:129 | - |
| W-654 | `badgeScale` | Size of the dot, 0.2 to 0.9; default 0.45; Dot only | manifest.json:136 | - |
| W-655 | `tintWhenUnread` | Colors the icon when there is unread; default off; Mono and Glyph only | manifest.json:146 | - |
| W-656 | `hideMode` | "Special workspace" (default) or "Never hide" | manifest.json:153 | - |
| W-657 | `specialWorkspace` | Default `scratchpad` | manifest.json:164 | - |
| W-658 | `openInSpecial` | Opens over the current workspace; default on | manifest.json:171 | - |
| W-659 | `autoStart` | Starts 2.5 s after the shell, once; default off | manifest.json:178; Widget.qml:262 | - |
| W-660 | `launchForeground` | Default on; off: starts hidden | manifest.json:185 | - |
| W-661 | `dimWhenClosed` | Default on | manifest.json:192 | - |
| W-662 | `hideWhenNotRunning` | Default off | manifest.json:198 | - |
| W-663 | `middleClickCloses` | Default on | manifest.json:204 | - |
| W-664 | `hoverPreview` | The hover card; default on | manifest.json:210 | - |
| W-665 | `previewRows` | Chats in the card, 1 to 20; default 6 | manifest.json:216 | `unread` |
| W-666 | `previewMessages` | Messages for each chat, 1 to 5; default 3 | manifest.json:225 | `unread` limit |
| W-667 | `notifications` | Default on | manifest.json:235 | `notify` |
| W-668 | `notificationText` | Default on | manifest.json:242 | `notify` |
| W-669 | `mutedIndicator` | While paused: Bell (default; bell off on the icon, icon at 0.45), Dim or None | manifest.json:249; Widget.qml:141; Widget.qml:597-606 | - |

## Updater

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-670 | Automatic check | 20 s after the start, then each 6 hours; reads the manifest on GitHub | core/Updater.qml:126-127 | - |
| W-671 | Manual check | Says: up to date, version X available, or could not check and why | core/Updater.qml:130-155 | - |
| W-672 | Update | Runs in a floating Omarchy terminal: shows the diff, asks, installs, restarts the shell | core/Updater.qml:164-213 | - |
| W-673 | Window comes back | After the restart the window opens (1.5 s), then the result shows (0.9 s) | core/Updater.qml:259-298 | - |
| W-674 | Result messages | Already the latest, updated, cancelled, not updated and why | core/Updater.qml:259-293 | - |
| W-675 | Other installation types | A git checkout, or a manual copy, gets a text on how to update | core/Updater.qml:69-76; core/Updater.qml:167 | - |
| W-676 | Developer switch | `updateDev` in settings.json or `OMAWHATS_UPDATE_DEV=1`; no UI | core/Updater.qml:26 | - |

## Language and formats

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-677 | Two languages | English and pt-BR for all texts | Service.qml:77 | - |
| W-678 | Default language | pt-BR when the system language, the time zone or the phone number is from Brazil; else English | Service.qml:43-54 | - |
| W-679 | Phone format | "+55 11 91234-5678", "+1 234-567-8901", groups for other countries | lib/Util.js:141 | - |
| W-680 | File size | Base 1000, a comma in pt-BR | lib/Util.js:122 | - |
| W-681 | Dates | Day/month in pt-BR, month/day in English | lib/Util.js:42 | - |
| W-682 | Search without accents | Names, emoji and results ignore case and accents | lib/Util.js:181 | - |

## Theme, zoom and motion

| ID | Feature | Behavior | Source | Bridge |
|---|---|---|---|---|
| W-683 | Omarchy theme | All colors come from the shell palette and `colors.toml` (`~/.local/state/omarchy/current/theme/`); dark or light comes from the luminance of the background | Theme.qml:31-98; Theme.qml:147-163 | - |
| W-684 | Live theme change | The app changes colors with the theme, without a restart | Theme.qml:165-170 | - |
| W-685 | Author and avatar colors | 12 name colors and the avatar pairs, by a hash of the id | Theme.qml:101-113 | - |
| W-686 | Font | Theme font or sans-serif; Noto Color Emoji for emoji | Theme.qml:122-123; Service.qml:457 | - |
| W-687 | Zoom | All sizes scale, 70% to 180% | Service.qml:75; Shortcuts.qml:22 | - |
| W-688 | Photo fallback | Initials on a color, or a person or group silhouette | Avatar.qml:25-47 | `avatar` |
| W-689 | Photos asked in groups | Requests for avatars go together each 60 ms | core/Store.qml:109-135 | `avatar` |
| W-690 | Motion list | Icon button 90 ms; send button and toggles 120; toast and drawer 180; poll bar 180; day chip and scrollbar 200; flash 300 ms. Dialogs, menus, the info panel and the viewer have no animation | IconButton.qml:29; Composer.qml:670; SettingsView.qml:51-57; AppWindow.qml:302; SidePanel.qml:34; Bubble.qml:744; MessageList.qml:217; ThinScroll.qml:17; MessageRow.qml:165 | - |

## App settings in `settings.json`

| Key | Default | Row or use |
|---|---|---|
| `lang` | by system | Language |
| `clock` | `24h` | Clock |
| `enterSends` | true | Enter sends the message |
| `doodle` | true | Chat doodles |
| `autoPhotos` | true | Download photos automatically |
| `font` | `theme` | Theme font |
| `zoom` | 1.0 | Zoom |
| `readReceipts` | true | Read receipts |
| `notifications` | true | Used only when no bar widget is present; else the widget setting is the owner |
| `notificationPreview` | true | Same; the widget key is `notificationText` |
| `reactionNotifications` | true | Reactions |
| `sound` | false | Sounds |
| `soundFile` | empty | No UI |
| `updateCheck` | true | Check for updates |
| `updateDev` | false | No UI |
| `windowWidth`, `windowHeight` | 1280, 820 | Window size remembered |
| `sideWidth` | 0 (auto) | Side panel drag |
| `pausedUntil` | 0 | Pause, Unix seconds |
| `accountDrafts` | {} | Drafts by account and chat |
| `recentEmoji` | 8 emoji | Recent emoji |

## Behaviors to decide on, not to copy blindly

These come from the code as it is. Exact parity includes them; the owner may prefer to correct them.

- Search results have no keyboard navigation. Enter opens only a chat, not a contact or a message.
- A click on the waveform of a note that is not loaded plays it from the beginning, not from that point.
- The media view opens videos in mpv, not in the viewer.
- "Starred messages" in the info panel opens the starred messages of all chats, not of that chat.
- "Mark all as read" also marks the archived chats.
- Skin tone data exists, but there is no selector.
- The group invite card, the event card and "Linked device" have no action. Business buttons without a URL do nothing.
- "Delete" in the message menu starts the selection mode; the dialog comes only after the bin button.
- The empty text of the starred messages speaks of "tap and hold", but the action is in the message menu.
- "Until next week" is only in the account menu. The date picker is only in the bar menu.
- Ctrl+0 (zoom 100%) and Ctrl+Shift+C (inline code) work but are not in the shortcut list.

## Not in the app

Status, channels, communities, starting or answering calls, creating polls, events or groups, group administration, blocking, reporting, sending a location or contact, disappearing message timer, zoom in the viewer, skin tone selector, wallpaper choice, and more than one account.

## Cross-check

Made by script from the source tree. Each item is in at least one row.

### UI files (46)

| Item | Rows |
|---|---|
| AccountMenu | W-471, W-472, W-473, W-474, W-475, W-476 and 11 more |
| Album | W-266, W-267, W-268 |
| AppWindow | W-001, W-018, W-028, W-029, W-030, W-031 and 28 more |
| Avatar | W-064, W-688 |
| Bubble | W-199, W-211, W-212, W-213, W-214, W-215 and 60 more |
| ChatRow | W-064, W-065, W-066, W-067, W-068, W-069 and 15 more |
| ChatsView | W-061, W-062, W-084, W-086, W-087, W-088 and 21 more |
| Chip | W-571 |
| Clip | W-575 |
| Composer | W-044, W-315, W-348, W-349, W-350, W-351 and 40 more |
| Conversation | W-151, W-152, W-153, W-154, W-156, W-157 and 32 more |
| DialogHost | W-040, W-314, W-386, W-387, W-388, W-389 and 32 more |
| DocumentCard | W-285, W-286, W-287, W-288, W-289 |
| EmojiPanel | W-402, W-403, W-404, W-405, W-406, W-409 and 1 more |
| Icon | W-568 |
| IconButton | W-567, W-690 |
| InfoPanel | W-425, W-426, W-427, W-428, W-429, W-430 and 40 more |
| InlineVideo | W-257, W-258, W-259, W-261, W-263, W-264 |
| Intro | W-146, W-147, W-148, W-149, W-150 |
| LineEdit | W-570 |
| LinkCard | W-245, W-246 |
| LoginView | W-002, W-003, W-004, W-005, W-006, W-007 and 10 more |
| MediaViewer | W-260, W-412, W-413, W-414, W-415, W-416 and 8 more |
| MenuLayer | W-040, W-334, W-335, W-561, W-562, W-563 and 2 more |
| MessageList | W-178, W-180, W-183, W-184, W-185, W-186 and 8 more |
| MessageRow | W-181, W-182, W-184, W-191, W-194, W-195 and 7 more |
| MetaContent | W-219, W-220, W-221 |
| NewChatView | W-133, W-134, W-135, W-136, W-137, W-138 and 4 more |
| Notices | W-053, W-054, W-055, W-056, W-057, W-058 and 2 more |
| PersonRow | W-572 |
| Quote | W-217 |
| Rail | W-045, W-046, W-047, W-048, W-049, W-050 and 2 more |
| SearchPill | W-119, W-120, W-121 |
| SearchResults | W-124, W-126, W-127, W-128, W-129, W-130 and 2 more |
| SettingsView | W-517, W-518, W-519, W-520, W-521, W-522 and 18 more |
| Shortcuts | W-542, W-543, W-544, W-545, W-546, W-547 and 14 more |
| SidePanel | W-573, W-690 |
| StarredView | W-143, W-144, W-145 |
| SubHeader | W-574 |
| Theme | W-028, W-210, W-213, W-683, W-684, W-685 and 1 more |
| ThinScroll | W-569, W-690 |
| Ticks | W-222, W-223, W-224, W-225, W-226 |
| Tip | W-566 |
| VisualMedia | W-247, W-248, W-249, W-251, W-253, W-255 and 5 more |
| VoiceNote | W-275, W-276, W-277, W-278, W-279, W-280 and 1 more |
| WheelScroll | W-090, W-193 |

### Bridge commands (42)

| Item | Rows |
|---|---|
| chats | W-036, W-046, W-063, W-080, W-081, W-364 and 1 more (the UI only uses the event with this name; it never sends the command) |
| history | W-026, W-084, W-131, W-142, W-144, W-177 and 7 more |
| older | W-179 |
| unread | W-618, W-623, W-624, W-665, W-666 |
| send | W-349, W-352, W-360, W-368, W-370, W-376 |
| link_preview | W-375, W-376 |
| react | W-232, W-334, W-335, W-511, W-513 |
| vote | W-310, W-311 |
| edit | W-344, W-362, W-509 |
| delete_msgs | W-207, W-274, W-346, W-504, W-505 |
| star | W-205, W-271, W-341, W-419 |
| send_file | W-379, W-380, W-381, W-389, W-392, W-393 and 2 more |
| read | W-196, W-197, W-518 |
| chat_action | W-101, W-104, W-105, W-106, W-107, W-108 and 31 more |
| search | W-125, W-126, W-127, W-456, W-457, W-551 |
| media_list | W-435, W-460, W-461, W-462, W-463 |
| msg_info | W-336, W-465, W-466, W-467, W-468, W-469 |
| contacts | W-133, W-134, W-543 |
| starred | W-047, W-100, W-143, W-436 |
| profile | W-152, W-156, W-165, W-195, W-213, W-238 and 17 more |
| set_name | W-492 |
| set_about | W-495 |
| set_photo | W-490, W-491 |
| avatar | W-050, W-064, W-151, W-195, W-488, W-688 and 1 more |
| subscribe | W-084, W-160 |
| typing | W-075, W-076, W-153, W-154, W-155, W-359 and 1 more |
| presence | W-025, W-160, W-161 |
| sticker_fav | W-343 |
| stickers | W-403, W-409 |
| send_sticker | W-410 |
| forward | W-206, W-270, W-340, W-420, W-508 |
| chat_subs | W-506 |
| download | W-249, W-251, W-253, W-256, W-263, W-264 and 9 more |
| play | W-278, W-282, W-283 |
| pause | W-261, W-278 |
| resume | W-278 |
| seek | W-279 |
| speed | W-281 |
| stop | W-284 |
| pair_phone | W-013, W-014, W-015 |
| notify | W-576, W-578, W-579, W-580, W-581, W-582 and 2 more |
| logout | W-103, W-486, W-501, W-539 |

### Manifest settings (24)

| Item | Rows |
|---|---|
| iconStyle | W-646 |
| glyph | W-647 |
| glyphSize | W-648 |
| glyphOffsetY | W-649 |
| badge | W-650 |
| badgeLayout | W-651 |
| directColor | W-652 |
| groupColor | W-653 |
| badgeScale | W-654 |
| tintWhenUnread | W-655 |
| hideMode | W-656 |
| specialWorkspace | W-657 |
| openInSpecial | W-658 |
| autoStart | W-659 |
| launchForeground | W-660 |
| dimWhenClosed | W-661 |
| hideWhenNotRunning | W-662 |
| middleClickCloses | W-663 |
| hoverPreview | W-664 |
| previewRows | W-665 |
| previewMessages | W-666 |
| notifications | W-667 |
| notificationText | W-668 |
| mutedIndicator | W-669 |
