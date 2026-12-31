![Bloodtype: all your Slacks and WhatsApps in one bloody inbox](docs/readme/capa.webp)

<p align="center">A native desktop app for <a href="https://omarchy.org">Omarchy</a>, written in <a href="https://blood-lang.org">Blood</a>. No Electron.<br>WhatsApp runs on <a href="https://github.com/leonavas/rustzap">rustzap</a>, a Rust port of <a href="https://github.com/tulir/whatsmeow">whatsmeow</a>.</p>

![The inbox with WhatsApp and Slack conversations together, and a WhatsApp group open](docs/readme/inbox.webp)

Round portraits are WhatsApp. Square ones are Slack. You always know where a message came from, without reading a label.

> [!WARNING]
> Bloodtype is at an early stage (0.1.0). It has been tested mostly against the demo servers in this repository, and the WhatsApp side much less than Slack with real accounts. It is unofficial: see [Before you connect an account](#before-you-connect-an-account).

## What it does

- **One inbox** for every account, newest first, with filters for unread and mentions. You can also open each account by itself, with Slack's sections and channels or WhatsApp's filters and archive.
- **As many accounts as you want** from each network, at the same time.
- **Each network keeps its own features.** Slack has threads, Block Kit, Later, Activity and custom emoji. WhatsApp has bubbles, voice messages, stickers, polls and disappearing messages.
- **Ctrl+K finds everything**: people, channels, messages, files and actions, in all accounts, with a preview beside the results.
- **Your Omarchy theme, or ours.** Colors come from the current theme and change with it, live. Or keep the blood red of these pictures: Settings > Appearance > Colors.
- **Made for the keyboard**, in English and Brazilian Portuguese.
- **A widget for the Omarchy bar**, with unread badges and a preview of what waits. See [`plugin/`](plugin/README.md).

| Slack | Ctrl+K |
|---|---|
| ![A Slack channel with code, reactions and an app message](docs/readme/slack.webp) | ![Search over all accounts with a preview](docs/readme/search.webp) |

## How much it weighs

| | |
|---|---|
| App binary | 13 MB, plus 9 MB for the `wgpu-native` library |
| Memory, window only | 100 to 130 MB |
| Memory, with the helper processes | 200 to 220 MB |
| Video memory | 230 to 260 MB |
| CPU when idle | about 0% |

Measured on a release build on Linux with an NVIDIA GPU, with the demo's four accounts and with real Slack accounts. Memory is PSS. The WhatsApp helper is not in these numbers: each WhatsApp account runs one more process.

## Try it without an account

The demo uses invented people and local fake servers. It does not touch your accounts, settings or keyring.

After you [set up the build](#build-and-install):

```sh
. ./env.sh
blood pkg fetch
blood build bloody.main --release -o bloody
./bloody --demo --lang=en
```

For the people of the pictures, a fan tribute to *Dexter*:

```sh
BLOODY_DEMO_CAST=dexter ./bloody --demo --lang=en --colors=original
```

## Build and install

There are no ready-made binaries yet. You need Omarchy (Arch Linux, Hyprland, Wayland) and a Vulkan driver.

**1. System packages**

```sh
sudo pacman -S --needed clang wayland libxcb libxkbcommon freetype2 harfbuzz fontconfig \
  python libsecret qt6-webengine mpv ffmpeg
```

`qt6-webengine` opens the Slack sign-in window. `mpv` and `ffmpeg` play audio and video. `libsecret` keeps the Slack sessions in your keyring.

**2. Blood**

Install it from [blood-lang.org](https://blood-lang.org). The version that this project uses is the `ref` in [`package.lock`](package.lock). Other versions may not compile it.

**3. wgpu-native v29**

Unpack a [wgpu-native v29 release](https://github.com/gfx-rs/wgpu-native/releases) in `~/.local/wgpu-native`, so that it has `include/` and `lib/`. Then create the compiler wrapper that `env.sh` points to:

```sh
cat > ~/.local/wgpu-native/wgpu-cc <<'EOF'
#!/bin/sh
prefix="$HOME/.local/wgpu-native"
exec clang -DUI_LINUX_HAS_WGPU=1 -isystem "$prefix/include" -L"$prefix/lib" -Wl,-rpath,"$prefix/lib" "$@"
EOF
chmod +x ~/.local/wgpu-native/wgpu-cc
```

**4. Install**

```sh
tools/install.sh --dry-run   # shows what it would do
tools/install.sh --bar       # builds and installs the app and the bar widget
```

Leave out `--bar` if you do not want the widget. `tools/install.sh --remove` uninstalls the app and keeps your accounts and settings.

The first WhatsApp account downloads [rustzap](https://github.com/leonavas/rustzap) 0.2.0 from its GitHub release, about 6 MB, and checks its SHA-256.

## Shortcuts

`Ctrl+/` or `F1` shows the full list in the app.

| Keys | Action |
|---|---|
| `Ctrl+K` | Search everything |
| `Ctrl+N` | New conversation |
| `Ctrl+F` | Search in the open conversation |
| `Alt+↑` `Alt+↓` | Previous or next conversation |
| `Alt+Shift+↑` `Alt+Shift+↓` | The same, unread only |
| `Ctrl+1` | Inbox |
| `Ctrl+2` to `Ctrl+9` | Accounts, in the order of the side bar |
| `Ctrl+Shift+D` | Fold the list down to the portraits |
| `Shift+Esc` | Mark everything as read |

## Before you connect an account

- Bloodtype is not affiliated with, endorsed by or sponsored by Slack, Salesforce, WhatsApp or Meta. Their names are trademarks of their owners.
- It does not use official APIs for third-party apps. WhatsApp connects as a linked device through [rustzap](https://github.com/leonavas/rustzap), a Rust port of [whatsmeow](https://github.com/tulir/whatsmeow). Slack uses the session of your own sign-in. Either service can change or block this, or act on the account. Your company may also have rules about it.
- The network helpers talk to Slack and WhatsApp directly. There is no Bloodtype server.
- Slack sessions stay in your system keyring. If the keyring does not accept them, they go to `~/.config/bloody-chat/accounts.json`, a file that only your user can read. WhatsApp sessions and messages stay in `~/.local/share/bloody-chat`, in folders that only your user can open. These folders keep the app's old name, Bloody Chat.

## How it is built

The interface never talks to the network. Small helper processes do that and exchange JSON lines with the app. For WhatsApp the helper is [rustzap](https://github.com/leonavas/rustzap), a port of [whatsmeow](https://github.com/tulir/whatsmeow) to Rust, with one process for each account.

| Folder | What is there |
|---|---|
| [`app/`](app) | The window: inbox, conversation, search, settings |
| [`pkg/`](pkg) | Libraries: state, network adapters, message composer, theme, and a patched copy of Blood's `ui` |
| [`helpers/`](helpers) | Slack and desktop (Python), the demo servers, and notes about rustzap |
| [`plugin/`](plugin) | The Omarchy bar widget (QML) |

More detail, in Portuguese: [architecture](ARCHITECTURE.md), [design](DESIGN.md) and [current state](PLAN.md).

Bloodtype follows [Omaslack](https://github.com/leonavas/omaslack) and [Omawhats](https://github.com/leonavas/omawhats), and its Slack helper comes from Omaslack.

## License

[Apache 2.0](LICENSE). Parts from other projects keep their own licenses, in the `LICENSE` and `NOTICE` files of their folders. rustzap is a separate program under the [MPL-2.0](https://github.com/leonavas/rustzap/blob/v0.2.0/rust/LICENSE); it is downloaded, not included here.
