#!/usr/bin/env python3
"""Janela de login falsa: mesmos argumentos e mesmas linhas do Login.qml, sem janela.

login.py -- <profileDir> <times conhecidos> <idioma> <workspace|""> <cacheDir> <userAgent> <challenge>
"""

import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

TEAMS = {"T0DEMO": "acme", "T0SIDE": "sideprojects"}


def say(kind, text):
    print("qml: SLACKQS-%s %s" % (kind, text), file=sys.stderr, flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    profile, known, lang, workspace, cache, ua, challenge = (args + [""] * 7)[:7]
    known = [t for t in known.split(",") if t]
    pause = float(os.environ.get("BLOODY_DEMO_LOGIN_WAIT", "2"))
    if not re.fullmatch(r"[a-f0-9]{64}", challenge):
        challenge = ""
    time.sleep(pause / 2)
    say("STATUS", "Lendo a sessão…" if lang.startswith("pt") else "Reading the session…")
    fresh = [t for t, d in TEAMS.items() if t not in known and workspace in ("", d)]
    if os.environ.get("BLOODY_DEMO_LOGIN_CANCEL") or not fresh or not challenge:
        time.sleep(pause)
        sys.exit(0 if fresh else 1)
    if profile:
        Path(profile).mkdir(mode=0o700, parents=True, exist_ok=True)
        db = sqlite3.connect(Path(profile) / "Cookies")
        with db:
            db.execute("create table if not exists cookies (name text, value text, host_key text)")
            db.execute("delete from cookies")
            db.execute("insert into cookies values ('d', 'xoxd-demo-cookie', '.slack.com')")
        db.close()
    time.sleep(pause / 2)
    say("RESULT", challenge + " " + json.dumps({"token": "xoxc-demo-" + fresh[0], "team": fresh[0]}, separators=(",", ":")))
    time.sleep(min(1.2, pause))


if __name__ == "__main__":
    main()
