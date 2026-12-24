#!/usr/bin/env python3
"""Matriz de funcionalidades: docs/features/status.tsv (id, fatia, estado, nota).

matrix.py init              cria ou completa a matriz a partir dos inventários
matrix.py report            contagem por fatia e estado
matrix.py list FATIA [EST]  linhas do inventário de uma fatia
matrix.py set EST IDS [--note TXT]   ex.: set done W-001..W-019 S-044

Estados: todo, done (implementado), ok (validado no modo demo), na (não se aplica; exige nota)
"""
import collections, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs/features"
TSV = ROOT / "status.tsv"
STATES = ("todo", "done", "ok", "na")
SLICES = {
    "F00-base": ["Theme, zoom and motion", "Theme and motion", "Language and formats", "i18n and formats", "Menus and shared controls", "Shared controls", "Main window layout", "Window shell and layout"],
    "F01-contas": ["Build and login", "Connection and bridge process", "Login and accounts", "Account expiry and sign out", "Várias contas", "Data, cache and environment"],
    "F02-inbox": ["Rail", "Rail cards", "Notices above the chats", "Chat list", "Chat list filters and menu", "Chat menu", "Start screen", "Sidebar", "Sidebar menus", "Top bar and history", "Inbox unificado", "Lista colapsável", "Rodapé da conta"],
    "F03-conversa": ["Conversation header", "Message list", "Selection mode", "Bubble frame", "Text messages", "Group notices", "Message menu", "Conversation", "Message item", "Message toolbar and menu", "Reactions", "Rich text and message body"],
    "F04-conteudo": ["Photos, videos and GIFs", "Albums", "Voice notes and audio", "Other message types", "Polls", "Block Kit", "Attachments and link previews", "Work objects", "Snippets"],
    "F05-composer": ["Message box", "Mentions", "Emoji by name", "Link preview before sending", "Attachments", "Voice recording", "Emoji and sticker panel", "Composer", "Autocomplete", "Emoji picker and emoji"],
    "F06-threads-views": ["Threads", "DMs", "Activity", "Later", "Drafts", "Starred messages"],
    "F07-ctrlk": ["Search", "New chat", "Ctrl+K unificado"],
    "F08-perfil": ["Info panel: contact and group", "Info panel: business", "Info panel: search in the chat", "Info panel: media, links and docs", "Message info", "Profile", "Channel details"],
    "F09-midia-arquivos": ["Media viewer", "Files", "Downloads", "Files and system"],
    "F10-dialogos-conta": ["Account menu", "Profile and about dialogs", "Other dialogs", "Dialogs", "Status, pause and presence"],
    "F11-config": ["Settings", "Keyboard shortcuts", "Preferences", "Shortcuts"],
    "F12-sistema": ["Desktop notifications", "Window, scratchpad and IPC", "Window, launch and scratchpad", "Notifications", "Links and IPC"],
    "F13-barra": ["Bar widget", "Bar hover card", "Bar menu", "Bar settings (manifest)"],
    "F14-updater": ["Updater"],
    "F15-lacunas": ["Known gaps"],
}
AREA = {a: s for s, areas in SLICES.items() for a in areas}


def inventory():
    rows, area = collections.OrderedDict(), None
    for name in ("whatsapp.md", "slack.md", "unified.md"):
        for line in (ROOT / name).read_text().splitlines():
            if line.startswith("## "):
                area = line[3:].strip()
            m = re.match(r"\| *([WSU]-\d+) *\|", line)
            if m:
                if m[1] in rows:
                    sys.exit("id repetido: " + m[1])
                if area not in AREA:
                    sys.exit("área sem fatia: " + area)
                rows[m[1]] = (area, line)
    return rows


def load():
    if not TSV.exists():
        return {}
    return {p[0]: p[1:] for p in (l.split("\t") for l in TSV.read_text().splitlines()[1:])}


def save(st):
    TSV.write_text("id\tfatia\testado\tnota\n" + "".join("\t".join([k, *v]) + "\n" for k, v in st.items()))


def ids(args, inv):
    for a in args:
        m = re.fullmatch(r"([WSU])-(\d+)(?:\.\.(?:[WSU]-)?(\d+))?", a)
        if not m:
            sys.exit("id inválido: " + a)
        w = len(m[2])
        for n in range(int(m[2]), int(m[3] or m[2]) + 1):
            k = next((i for i in (f"{m[1]}-{n:0{w}d}", f"{m[1]}-{n:03d}", f"{m[1]}-{n}") if i in inv), None)
            if not k:
                sys.exit(f"não existe: {m[1]}-{n}")
            yield k


def main(argv):
    inv, st = inventory(), load()
    cmd = argv[0] if argv else "report"
    if cmd == "init":
        save({k: st.get(k, [AREA[a], "todo", ""]) for k, (a, _) in inv.items()})
    elif cmd == "report":
        c = collections.Counter((v[0], v[1]) for v in st.values())
        print(f"{'fatia':<20}" + "".join(f"{s:>7}" for s in STATES))
        for s in SLICES:
            print(f"{s:<20}" + "".join(f"{c[s, e]:>7}" for e in STATES))
        print(f"{'total':<20}" + "".join(f"{sum(v for (_, e), v in c.items() if e == x):>7}" for x in STATES))
        miss = set(inv) ^ set(st)
        print("sem correspondência:", len(miss))
    elif cmd == "list":
        for k, v in st.items():
            if v[0].startswith(argv[1]) and (len(argv) < 3 or v[1] == argv[2]):
                print(v[1], inv[k][1])
    elif cmd == "set":
        note = ""
        if "--note" in argv:
            i = argv.index("--note"); note = argv[i + 1].replace("\t", " ").replace("\n", " "); argv = argv[:i]
        if argv[1] not in STATES or (argv[1] == "na" and not note):
            sys.exit("estado inválido, ou na sem nota")
        ks = list(ids(argv[2:], inv))
        for k in ks:
            st[k] = [st[k][0], argv[1], note or st[k][2]]
        save(st)
        print(len(ks), "linhas")
    else:
        sys.exit(__doc__)


main(sys.argv[1:])
