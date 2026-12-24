# Bloody Chat on the Omarchy bar

Badges, a card with what waits in WhatsApp and Slack, reactions that float up from the icon, and a menu. The widget has no network code and no account data: it talks only to the app, as `PROTOCOL.md` says.

Install the app and the widget, from the root of the project:

```bash
tools/install.sh --bar             # add --dry-run to see what it does
tools/install.sh --remove          # accounts and settings stay
```

Make the app open `slack://` and `whatsapp://` links (optional):

```bash
xdg-mime default bloody-chat.desktop x-scheme-handler/slack x-scheme-handler/whatsapp
```

Left click shows or hides the window, middle click closes it, right click opens the menu. In the card, a click opens the conversation and a middle click marks it as read. The settings are in the widget's settings of Omarchy (`manifest.json`).

Test without touching your desktop: `tools/desk.sh start`, then see `tools/bar_check.py` and `tools/pointer.py`.
