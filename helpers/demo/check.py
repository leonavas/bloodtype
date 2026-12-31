#!/usr/bin/env python3
"""Compara os dois processos falsos com os documentos do contrato. Sai com 1 se algo não bate."""

import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent.parent / "docs" / "features"
CLOCK = 1800000000
TMP = Path(tempfile.mkdtemp(prefix="bloody-demo-check-"))
problems, notes = [], []


def bad(*a):
    problems.append(" ".join(map(str, a)))


class Proc:
    all = []
    watch = None

    def __init__(self, argv, script=None, speed=0, extra_env=None):
        Proc.all.append(self)
        self.log = []
        self.q = queue.Queue()
        if script is not None:
            f = TMP / ("s%d.jsonl" % len(list(TMP.glob("s*.jsonl"))))
            f.write_text("\n".join(json.dumps(s) for s in script))
            argv = argv + ["--script", str(f)]
        clean = {k: v for k, v in os.environ.items() if not k.startswith("BLOODY_")}
        dirs = {"XDG_%s" % n: str(TMP / n.lower()) for n in ("CACHE_HOME", "CONFIG_HOME", "DATA_HOME", "RUNTIME_DIR")}
        for d in dirs.values():
            os.makedirs(d, mode=0o700, exist_ok=True)
        self.p = subprocess.Popen([sys.executable, "-u", "-I", *argv, "--speed", str(speed), "--clock", str(CLOCK)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**clean, **dirs, **(extra_env or {})})
        threading.Thread(target=self.read, daemon=True).start()
        self.err = []
        threading.Thread(target=lambda: self.err.extend(self.p.stderr), daemon=True).start()

    def read(self):
        for line in self.p.stdout:
            self.q.put(line)
        self.q.put(None)

    def send(self, **m):
        try:
            self.p.stdin.write(json.dumps(m).encode() + b"\n")
            self.p.stdin.flush()
        except OSError:
            pass

    def until(self, want, timeout=8):
        got, end = [], time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                line = self.q.get(timeout=max(0.01, end - time.monotonic()))
            except queue.Empty:
                break
            if line is None:
                break
            e = json.loads(line)
            self.note(e)
            got.append(e)
            if want(e):
                return got
        return got

    def drain(self, idle=0.12):
        got = []
        while True:
            try:
                line = self.q.get(timeout=idle)
            except queue.Empty:
                return got
            if line is None:
                return got
            got.append(json.loads(line))
            self.note(got[-1])

    def note(self, e):
        self.log.append(e)
        if self.watch:
            self.watch(e)

    def close(self):
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            self.p.wait(5)
        except subprocess.TimeoutExpired:
            bad("processo não saiu com o fim do stdin")
            self.p.kill()
        self.p.wait()
        for e in self.err:
            t = e.decode(errors="replace").strip()
            if "Traceback" in t or "falhou:" in t or re.search(r"\b\w+Error\b", t) or "desconhecido" in t:
                bad("stderr:", t[:300])


# ---------------------------------------------------------------- esquemas

NUM = (int, float)


def fit(v, s, path, strict=True):
    if isinstance(s, dict):
        if not isinstance(v, dict):
            return bad(path, "não é objeto:", repr(v)[:80])
        for k, sub in s.items():
            name, optional = k.rstrip("?"), k.endswith("?")
            if name not in v:
                if not optional:
                    bad(path, "sem o campo", name)
            else:
                fit(v[name], sub, path + "." + name, strict)
        if strict:
            for k in v:
                if k not in s and k + "?" not in s:
                    bad(path, "campo fora do contrato:", k)
    elif isinstance(s, list):
        if not isinstance(v, list):
            return bad(path, "não é lista:", repr(v)[:80])
        for i, x in enumerate(v):
            fit(x, s[0], "%s[%d]" % (path, i), strict)
    elif isinstance(s, (set, frozenset)):
        if v not in s:
            bad(path, "valor fora do contrato:", repr(v)[:80])
    elif callable(s) and not isinstance(s, type):
        s(v, path)
    elif s in (int, NUM):
        if isinstance(v, bool) or not isinstance(v, s):
            bad(path, "não é número:", repr(v)[:80])
    elif not isinstance(v, s):
        bad(path, "tipo errado:", repr(v)[:80])


def section(doc, start, end):
    t = doc.split("\n" + start, 1)[1]
    return t.split("\n" + end, 1)[0]


def first_column(text):
    out = []
    for line in text.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            out += re.findall(r"`([^`]+)`", line.split("|")[1])
    return out


# ---------------------------------------------------------------- WhatsApp

KINDS = set("text image video gif ptv audio ptt document sticker location live_location contact poll event invite call card system revoked view_once placeholder unsupported".split())
SYS = set("group_create group_subject group_icon group_description group_restrict group_announce group_add group_remove group_leave group_join group_promote group_demote change_number ephemeral security_code pin unpin".split())
OUTCOMES = set("answered elsewhere missed rejected unanswered ongoing".split())
RO = {"official", "admins", "left", "cant"}
STATUS = {-1, 0, 1, 2, 3, 4}


def existing(v, path):
    if not isinstance(v, str) or not v.startswith("/"):
        bad(path, "não é caminho absoluto:", repr(v)[:80])
    elif not Path(v).is_file():
        bad(path, "arquivo não existe:", v)


def path_or_empty(v, path):
    if v != "":
        existing(v, path)


def maybe(s):
    return lambda v, path: v is None or fit(v, s, path)


def wave(v, path):
    if len(v) != 64 or any(not isinstance(x, int) or not 0 <= x <= 100 for x in v):
        bad(path, "onda fora do contrato")


PERSON = {"jid": str, "name": str}
MEDIA = {"kind": {"audio", "image", "video", "ptv", "document", "sticker"}, "mime?": str, "secs?": int, "ptt?": bool, "w?": int, "h?": int, "thumb?": str, "gif?": bool, "file?": str, "size?": int, "name?": str, "pages?": int, "wave?": wave, "animated?": bool}
LOC = {"lat": maybe(NUM), "lon": maybe(NUM), "name?": str, "addr?": str, "url?": str}
SYS_X = {"type": SYS, "value?": (str, bool, int), "people?": [PERSON]}
CALL = {"video": bool, "group?": bool, "outcome": OUTCOMES, "secs?": int, "id?": str, "phone?": bool}
X = {
    "text": {"link": {"url": str, "title": str, "desc": str, "image?": str, "w?": int, "h?": int}, "thumb?": str}, "location": {"loc": LOC, "thumb?": str}, "live_location": {"loc": LOC, "thumb?": str},
    "contact": {"contacts": [{"name": str, "phones": [{"number": str, "wa?": str}]}]}, "poll": {"poll": {"options": [str], "multi": bool}}, "event": {"event": {"name": str, "desc": str, "start": int, "end": int, "canceled": bool, "place?": str}},
    "invite": {"invite": {"group": str, "jid": str, "code": str}, "thumb?": str}, "call": {"call": CALL}, "view_once": {"of": str}, "system": {"sys": SYS_X},
}
REACTION = {"emoji": str, "count": int, "mine?": bool, "by": [PERSON]}
MSG = {"chat": str, "id": str, "sender": str, "name": str, "from_me": bool, "ts": int, "expires_at?": int, "kind": KINDS, "text?": str, "edited?": bool, "star?": bool, "status": STATUS, "fwd?": int,
       "quote?": {"id": str, "from": str, "name": str, "kind": KINDS, "text?": str, "thumb?": str}, "mentions?": [{"user": str, "jid": str, "name": str, "me?": bool, "all?": bool}], "reactions?": [REACTION], "votes?": [{"count": int, "mine?": bool, "by?": [PERSON]}],
       "media?": MEDIA, "x?": dict, "card?": {"title?": str, "footer?": str, "buttons?": [{"text": str, "url?": str, "kind": {"url", "reply", "call", "copy", "list"}}]}}
LAST = {"id": str, "expires_at?": int, "from_me?": bool, "status?": STATUS, "kind": KINDS, "text?": str, "who?": str, "secs?": int, "file?": str, "x?": dict}
CHAT = {"jid": str, "name": str, "kind": {"user", "group", "self", "official"}, "phone?": str, "ts": int, "unread": int, "marked?": bool, "pin?": int, "archived?": bool, "mute?": int, "fav?": int, "ro?": RO, "verified?": bool, "last?": LAST}
ME = {"jid": str, "phone": str, "name": str, "lid": str, "business": bool, "businessName": str}
seen = {k: set() for k in ("kind", "sys", "outcome", "ro", "status", "chatkind", "features")}


def msg(m, path):
    fit(m, MSG, path)
    seen["kind"].add(m["kind"])
    seen["status"].add(m["status"])
    if "x" in m:
        if m["kind"] in X:
            fit(m["x"], X[m["kind"]], path + ".x")
        else:
            bad(path, "x em", m["kind"])
        if m["kind"] == "system":
            seen["sys"].add(m["x"]["sys"]["type"])
        if m["kind"] == "call":
            seen["outcome"].add(m["x"]["call"]["outcome"])
    if m["from_me"] and m["name"]:
        bad(path, "name não é vazio para mim")
    for f in ("edited", "star", "fwd", "quote", "mentions", "reactions", "votes", "card", "expires_at"):
        if f in m:
            seen["features"].add(f)
    md = m.get("media") or {}
    for f in ("gif", "animated", "wave", "thumb", "pages"):
        if f in md:
            seen["features"].add("media." + f)
    for f in ("thumb", "file"):
        if f in md:
            existing(md[f], path + ".media." + f)


def chat(c, path):
    fit(c, CHAT, path)
    seen["chatkind"].add(c["kind"])
    if "ro" in c:
        seen["ro"].add(c["ro"])
    for f in ("marked", "pin", "archived", "mute", "fav", "verified"):
        if f in c:
            seen["features"].add("chat." + f)
    if c["unread"]:
        seen["features"].add("chat.unread")


def rows(v, path):
    if any(not re.fullmatch("[01]+", r) or len(r) != len(v) for r in v):
        bad(path, "QR não é quadrado de 0 e 1")


HOURS = {"day": int, "mode": {"specific_hours", "open_24h", "appointment_only"}, "open": int, "close": int}
EVENTS = {
    "install": {"state": {"start", "done", "failed"}, "error?": {"arch", "download", "checksum"}}, "state": {"state": set("starting pairing qr_timeout paired connecting ready offline replaced refused logged_out".split()), "me?": ME, "why?": {"clock", "outdated", "banned"}, "until?": int}, "qr": {"code": str, "rows": rows, "timeout": int},
    "pair_code": {"code": str, "phone": str}, "sync": {"progress": int, "type": str}, "offline_sync": {"total": int, "done": bool}, "me": {"me": ME, "name": str}, "about": {"about": str}, "photo_set": {"removed": bool}, "chats": {"full": bool, "chats": [chat], "gone": [str]},
    "message": {"msg": msg, "new?": bool}, "history": {"chat": str, "msgs": [msg], "more": bool, "page": bool}, "older": {"chat": str, "asked": bool}, "refresh": {"chat": str, "older?": bool}, "removed": {"chat": str, "ids": [str], "expired?": bool}, "cleared": {"chat": str, "deleted": bool},
    "status": {"chat": str, "ids": [str], "status": STATUS}, "read": {"chat": str}, "reaction": {"chat": str, "id": str, "emoji": str, "who": str, "ts": int}, "typing": {"chat": str, "jid": str, "who": str, "state": {"composing", "recording", "paused"}}, "presence": {"jid": str, "online": bool, "last_seen?": int},
    "avatar": {"jid": str, "path": path_or_empty, "changed?": bool}, "photo": {"chat": str, "path": path_or_empty, "error?": str}, "media": {"chat": str, "id": str, "path?": existing, "error?": {"unavailable"}, "skipped?": bool}, "thumb": {"chat": str, "id": str, "path": existing},
    "player": {"chat": str, "id": str, "pos?": NUM, "dur?": NUM, "playing": bool, "ended?": bool, "error?": str}, "search": {"query": str, "chat": str, "contacts": [{"jid": str, "name": str, "phone": str}], "messages": [msg], "number?": {"jid": str, "phone": str, "exists": bool}},
    "media_list": {"chat": str, "kind": str, "msgs": [msg]}, "msg_info": {"chat": str, "id": str, "receipts": [{"jid": str, "name": str, "delivered": int, "read": int, "played": int}], "others?": int}, "contacts": {"contacts": [{"jid": str, "name": str, "phone": str, "push": str}]}, "starred": {"msgs": [msg]},
    "stickers": {"stickers": [{"hash?": str, "chat?": str, "id?": str, "path": existing, "fav?": bool}]}, "sticker_fav": {"chat": str, "id": str, "fav": bool}, "chat_subs": {"subs": dict}, "link_preview": {"url": str, "preview?": {"url": str, "title": str, "desc": str, "image?": existing, "w?": int, "h?": int}},
    "unread": {"chat": str, "msgs": [msg]}, "error": {"code": str, "text": str, "fatal?": bool},
    "profile": {"chat": str, "counts?": {"media": int, "docs": int, "links": int}, "starred?": int, "name?": str, "official?": bool, "error?": str, "group?": bool, "about?": str, "created?": int, "announce?": bool, "locked?": bool, "owner?": str,
                "members?": [{"jid": str, "name": str, "phone": str, "admin": bool, "me": bool, "push?": str}], "admin?": bool, "push?": str, "saved?": (str, bool), "phone?": str, "self?": bool, "business?": str, "biz?": bool, "common?": maybe([PERSON]), "description?": str, "website?": maybe([str]),
                "address?": str, "email?": str, "category?": str, "hours?": maybe([HOURS]), "tz?": int, "maps?": str},
}


def wa(name, script=None, *extra, data=None, **kw):
    d = TMP / (data or name)
    (d / "data").mkdir(parents=True, exist_ok=True)
    (d / "cache").mkdir(exist_ok=True)
    return Proc([str(HERE / "whatsapp.py"), str(d / "data"), str(d / "cache"), *extra], script, **kw)


def whatsapp():
    doc = (DOCS / "whatsapp-bridge.md").read_text("utf-8")
    six = section(doc, "## 6.", "## 7.")
    commands = [c for c in first_column(six.split("`chat_action.action`")[0]) if c != "c"]
    actions = [a for a in first_column(six.split("`chat_action.action`")[1])]
    events = [e for e in first_column(section(doc, "## 7.", "## 8.")) if e != "t"]
    codes = re.search(r"Codes emitted: `([^`]+)`", doc)[1].split()
    procs, answered, types, errors = [], {}, set(), set()

    def absorb(e):
        t = e.get("t")
        types.add(t)
        if t == "error":
            errors.add(e["code"])
        if t not in EVENTS:
            bad("evento fora do contrato:", t)
        else:
            fit({k: v for k, v in e.items() if k != "t"}, EVENTS[t], t)

    Proc.watch = staticmethod(absorb)

    def session(account, script=None, *extra):
        p = wa(account + str(len(procs)), script, "--account", account, *extra)
        procs.append(p)
        p.until(lambda e: e.get("t") == "state" and e["state"] == "ready")
        p.drain()
        full = [e for e in p.log if e["t"] == "chats"][-1]["chats"]
        p.chats = {c["jid"]: c for c in full}
        p.msgs = []
        for c in full:
            p.send(c="history", chat=c["jid"], limit=500)
        for e in p.drain():
            if e["t"] == "history":
                p.msgs += e["msgs"]
        return p

    def pick(p, **f):
        test = f.pop("test", lambda m: True)
        for m in reversed(p.msgs):
            if all(m.get(k) == v for k, v in f.items()) and test(m) and "ro" not in p.chats.get(m["chat"], {}):
                return m
        raise LookupError(f)

    def ask(p, want, label=None, **c):
        """Manda um comando e exige os eventos de `want`."""
        p.send(**c)
        got = p.drain(0.15 if c["c"] not in ("play", "resume", "download") else 0.3)
        names = [e["t"] for e in got]
        for w in want:
            if w not in names:
                bad("comando", label or c["c"], "sem", w, "veio", names)
        answered.setdefault(c["c"], True)
        return got

    for account in ("personal", "work"):
        p = session(account)
        group = next(c["jid"] for c in p.chats.values() if c["kind"] == "group" and "ro" not in c)
        user = next(c["jid"] for c in p.chats.values() if c["kind"] == "user" and "ro" not in c and c["jid"].endswith("@s.whatsapp.net"))
        other = pick(p, from_me=False, kind="text")
        got = ask(p, ["chats"], c="chats")
        if not got or not got[0].get("full"):
            bad("chats sem full")
        ask(p, ["history"], c="history", chat=user, limit=2, before=CLOCK, before_id="")
        ask(p, ["older", "refresh"], c="older", chat=user)
        ask(p, ["unread"], c="unread", chat=user, limit=5)
        got = ask(p, ["message", "status", "chats"], c="send", chat=group, text="  Oi *tudo* <b>&\u2028 @%s @all  " % other["sender"].split("@")[0], reply=other["id"])
        steps = [e["status"] for e in got if e["t"] == "status"]
        if list(dict.fromkeys(steps)) != [1, 2, 3]:
            bad("send: estados", steps)
        got = ask(p, ["link_preview"], c="link_preview", text="https://exemplo.test/pagina")
        ask(p, ["message"], label="send com preview", c="send", chat=user, text="veja https://exemplo.test/pagina", preview=got[-1].get("preview"))
        mine = pick(p, from_me=True, kind="text")
        ask(p, ["message"], c="react", chat=other["chat"], id=other["id"], text="🎉")
        ask(p, ["message"], label="react vazio", c="react", chat=other["chat"], id=other["id"], text="")
        ask(p, ["message"], c="edit", chat=mine["chat"], id=mine["id"], text="editada")
        ask(p, ["message"], c="star", chat=other["chat"], ids=[other["id"]], action="star")
        ask(p, ["message"], label="unstar", c="star", chat=other["chat"], ids=[other["id"]], action="unstar")
        for asset, kind in (("praia.jpg", "image"), ("barco.mp4", "video"), ("voz1.ogg", "ptt"), ("musica.mp3", "audio"), ("roteiro.pdf", "document"), ("s_feliz.webp", "sticker")):
            tmp = TMP / asset
            shutil.copy(HERE / "media" / asset, tmp)
            ask(p, ["message", "status"], label="send_file " + kind, c="send_file", chat=user, path=str(tmp), kind=kind, name=asset, caption="legenda", temp=True)
            if tmp.exists():
                bad("send_file temp não apagou o arquivo")
        ask(p, ["chats"], c="read", chat=user, quiet=False)
        ask(p, ["search"], c="search", text="a")
        ask(p, ["search"], label="search número", c="search", text="+55 20 90000-7771")
        ask(p, ["search"], label="search na conversa", c="search", text="o", chat=user)
        for kind in ("media", "docs", "links"):
            ask(p, ["media_list"], c="media_list", chat=group, kind=kind)
        gm = pick(p, from_me=True, test=lambda m: m["kind"] != "system")
        ask(p, ["msg_info"], c="msg_info", chat=gm["chat"], id=gm["id"])
        gg = next((m for m in p.msgs if m["from_me"] and m["chat"].endswith("@g.us") and m["kind"] == "text"), None)
        if gg:
            ask(p, ["msg_info"], c="msg_info", chat=gg["chat"], id=gg["id"])
        ask(p, ["contacts"], c="contacts")
        ask(p, ["starred"], c="starred")
        for j in p.chats:
            ask(p, ["profile", "photo"] if p.chats[j]["kind"] != "official" else ["profile"], label="profile " + j, c="profile", chat=j)
            ask(p, ["avatar"], c="avatar", chat=j)
        ask(p, ["me"], c="set_name", text="Nome Novo")
        ask(p, ["about"], c="set_about", text="Recado novo")
        ask(p, ["photo", "photo_set", "avatar"], c="set_photo", text=str(HERE / "media" / "praia.jpg"))
        ask(p, ["photo_set", "avatar"], label="tirar foto", c="set_photo", text="")
        ask(p, ["presence"], c="subscribe", chat=user)
        for s in ("composing", "recording", "paused"):
            ask(p, [], c="typing", chat=user, state=s)
        ask(p, [], c="presence", state="available")
        got = ask(p, ["stickers"], c="stickers")
        if account == "personal":
            st = pick(p, kind="sticker")
            ask(p, ["sticker_fav"], c="sticker_fav", chat=st["chat"], id=st["id"], action="favorite")
            fav = next(s for s in ask(p, ["stickers"], c="stickers")[-1]["stickers"] if s.get("fav"))
            ask(p, ["message", "status"], label="sticker recente", c="send_sticker", chat=user, **{"from": st["chat"], "id": st["id"]})
            ask(p, ["message", "status"], label="sticker favorito", c="send_sticker", chat=user, name=fav["hash"])
            poll = pick(p, kind="poll")
            ask(p, ["message"], c="vote", chat=poll["chat"], id=poll["id"], options=[poll["x"]["poll"]["options"][1]])
            ask(p, ["message"], label="tirar voto", c="vote", chat=poll["chat"], id=poll["id"], options=[])
            photo = pick(p, kind="image")
            ask(p, ["message", "status"], c="forward", chat=photo["chat"], ids=[photo["id"]], to=[user, group])
            paths = {}
            for kind in ("image", "video", "ptt", "document", "sticker", "audio", "gif", "ptv"):
                m = pick(p, kind=kind)
                got = ask(p, ["media"], label="download " + kind, c="download", chat=m["chat"], id=m["id"], auto=False)
                paths[kind] = next((e.get("path") for e in got if e["t"] == "media"), None)
            v = pick(p, kind="ptt")
            for c in ({"c": "play", "chat": v["chat"], "id": v["id"], "path": paths["ptt"], "pos": 0, "speed": 1.5}, {"c": "speed", "speed": 2}, {"c": "stop"}):
                ask(p, ["player"] if c["c"] == "play" else [], **c)
        else:
            m = pick(p, test=lambda m: bool(m.get("media")))
            ask(p, ["media"], c="download", chat=m["chat"], id=m["id"], auto=True)
        ask(p, ["chat_subs"], c="chat_subs")
        for a in sorted(actions, key=lambda a: a == "read"):
            if a not in ("clear", "delete"):
                ask(p, ["chats"], label="chat_action " + a, c="chat_action", chat=user, action=a, secs=3600)
        ask(p, ["message"], c="delete_msgs", chat=mine["chat"], ids=[mine["id"]], everyone=True)
        ask(p, ["removed"], label="apagar para mim", c="delete_msgs", chat=other["chat"], ids=[other["id"]], everyone=False)
        ask(p, ["cleared", "chats"], label="chat_action clear", c="chat_action", chat=user, action="clear")
        ask(p, ["message"], c="send", chat=user, text="de novo")
        ask(p, ["cleared", "chats"], label="chat_action delete", c="chat_action", chat=user, action="delete")
        ask(p, [], c="notify", app="x", title="t", text="b", icon="", exec="[]")
        ask(p, ["state"], c="logout")
        p.p.wait(5)
        if p.p.returncode != 0:
            bad("logout não saiu com 0")

    live = wa("player", None, "--account", "personal", speed=8)
    procs.append(live)
    live.until(lambda e: e.get("t") == "state" and e["state"] == "ready")
    v = next(m for m in procs[0].msgs if m["kind"] == "ptt" and m["media"].get("secs", 0) > 3)
    live.send(c="download", chat=v["chat"], id=v["id"])
    f = live.until(lambda e: e["t"] == "media")[-1]["path"]
    live.send(c="play", chat=v["chat"], id=v["id"], path=f, pos=0, speed=1)
    live.until(lambda e: e["t"] == "player")
    for c, want in (({"c": "pause"}, False), ({"c": "seek", "pos": 1.5}, False), ({"c": "resume"}, True)):
        live.send(**c)
        got = live.until(lambda e: e["t"] == "player" and e["playing"] == want, 2)
        answered[c["c"]] = bool(got)
        if not got or got[-1]["t"] != "player":
            bad(c["c"], "sem player")
    if not live.until(lambda e: e["t"] == "player" and e.get("ended"), 5)[-1].get("ended"):
        bad("player nunca termina")
    live.close()

    script = [{"at": i, **s} for i, s in enumerate([
        {"do": "message", "chat": "rafa", "text": "Oi! *tudo* bem?"}, {"do": "message", "chat": "rafa", "kind": "view_once", "of": "image"}, {"do": "burst", "chat": "rafa", "count": 3}, {"do": "edit", "chat": "rafa", "text": "corrigida"}, {"do": "react", "chat": "rafa", "from": "rafa", "emoji": "🔥"},
        {"do": "typing", "chat": "rafa", "for": 1}, {"do": "typing", "chat": "rafa", "state": "recording"}, {"do": "presence", "who": "rafa"}, {"do": "presence", "who": "rafa", "online": False}, {"do": "status", "chat": "rafa", "status": 4}, {"do": "delete", "chat": "rafa"}, {"do": "removed", "chat": "rafa"}, {"do": "expire", "chat": "rafa"},
        {"do": "call", "chat": "rafa"}, *({"do": "call", "chat": "rafa", "outcome": o, "video": True} for o in sorted(OUTCOMES)), {"do": "vote", "chat": "otavio", "id": "enquete", "from": "otavio", "options": [0]}, {"do": "read_elsewhere", "chat": "rafa"}, {"do": "chat", "chat": "rafa", "set": {"pin": CLOCK}}, {"do": "avatar", "who": "rafa", "photo": "p_bia"}, {"do": "me", "name": "Outro"}, {"do": "sync"},
        {"do": "offline", "for": 0.5, "missed": 2}, {"do": "replaced"}, {"do": "refused", "why": "banned", "secs": 3600}, {"do": "online"}, {"do": "clear", "chat": "bia"}, {"do": "emit", "event": {"t": "refresh", "chat": "x"}}])]
    p0 = session("personal")
    vote = pick(p0, kind="poll")
    groups = [j for j, c in p0.chats.items() if c["kind"] == "group" and "ro" not in c]
    for s in script:
        if s["do"] == "vote":
            s.update(chat=vote["chat"], id=vote["id"], options=[0])
            s["from"] = "bia"
    values = {"group_create": "Novo", "group_subject": "Assunto", "group_description": "Texto", "group_restrict": True, "group_announce": False, "ephemeral": 86400}
    script += [{"at": 60 + i, "do": "notice", "chat": groups[0], "from": "bia", "type": t, "live": i % 2 == 0, "people": ["rafa"], **({"value": values[t]} if t in values else {})} for i, t in enumerate(sorted(SYS))]
    p0.close()
    p = session("personal", script)
    p.drain()
    p.send(c="history", chat=groups[0], limit=500)
    p.drain()
    p.close()

    cases = [("send", {"chat": "U", "text": "x"}), ("send_file", {"chat": "U", "path": str(HERE / "media/praia.jpg"), "kind": "image"}), ("react", {"M": 1, "text": "🎉"}), ("vote", {"P": 1}), ("edit", {"mine": 1, "text": "y"}), ("forward", {"mine": 1, "to": "U"}), ("delete_msgs", {"mine": 1, "everyone": True}), ("delete_msgs", {"mine": 1, "everyone": False}),
             ("star", {"mine": 1}), ("set_name", {"text": "x"}), ("set_about", {"text": "x"}), ("set_photo", {"text": ""}), ("sticker_fav", {"S": 1, "action": "favorite"}), ("send_sticker", {"chat": "U", "name": "nada"}), ("link_preview", {"text": "https://a.test"}), ("profile", {"chat": "U"}), ("download", {"S": 1}),
             ("play", {"S": 1, "path": "/x"}), ("logout", {}), ("pair_phone", {"phone": "552090000001"}), *(("chat_action", {"chat": "U", "action": a}) for a in actions if a not in ("read",))]
    p = session("personal", [{"at": 0, "do": "fail", "cmd": c, "times": sum(1 for x, _ in cases if x == c)} for c in dict.fromkeys(c for c, _ in cases)])
    user = next(c["jid"] for c in p.chats.values() if c["kind"] == "user" and "ro" not in c and c["jid"].endswith("@s.whatsapp.net"))
    refs = {"M": pick(p, from_me=False, kind="text"), "P": pick(p, kind="poll"), "S": pick(p, kind="sticker"), "mine": pick(p, from_me=True, kind="text")}
    for c, args in cases:
        a = {}
        for k, v in args.items():
            if k in refs:
                m = refs[k]
                a.update(chat=m["chat"], id=m["id"], ids=[m["id"]])
                if k == "P":
                    a["options"] = [m["x"]["poll"]["options"][0]]
            else:
                a[k] = [user] if k == "to" else user if v == "U" else v
        ask(p, [], **{"c": c, **a})
    for jid, c in p.chats.items():
        if "ro" in c:
            ask(p, ["error"], label="send ro " + c["ro"], c="send", chat=jid, text="x")
    for j in [j for j in p.chats if j != user][:3]:
        p.send(c="chat_action", chat=j, action="pin")
    ask(p, ["error"], label="pin_limit", c="chat_action", chat=user, action="pin")
    ask(p, ["error"], c="pair_phone", phone="12")
    ask(p, ["error"], label="forward_some", c="forward", chat=refs["P"]["chat"], ids=[refs["P"]["id"]], to=[user])
    bot = [j for j in p.chats if "@bot" in j]
    p.send(c="desconhecido")
    p.p.stdin.write(b"lixo\n")
    p.close()
    for ro in sorted(RO - seen["ro"]):
        q = session("personal", [{"at": 0, "do": "chat", "chat": "rafa", "set": {"ro": ro}}])
        jid = next(j for j, c in q.chats.items() if c["name"].startswith("Rafa"))
        ask(q, ["error"], label="ro " + ro, c="send", chat=jid, text="x")
        q.send(c="chats")
        q.drain()
        q.close()

    d = TMP / "pair"
    p = wa("pair", None, "--pairing", "--pair-after", "2", "--install", "--qr-codes", "2", speed=60)
    procs.append(p)
    p.until(lambda e: e.get("t") == "qr")
    p.send(c="pair_phone", phone="+55 20 90000-0001")
    p.until(lambda e: e.get("t") == "sync" and e["progress"] == 100)
    p.close()
    p = wa("pair2", None, "--pairing", "--pair-after", "-1", "--qr-codes", "1", speed=200)
    procs.append(p)
    p.until(lambda e: e.get("t") == "state" and e["state"] == "qr_timeout")
    p.close()
    p = wa("fatal", [{"at": 0, "do": "error", "code": "fatal", "text": "database is locked", "fatal": True}])
    procs.append(p)
    p.until(lambda e: False, 2)
    p.p.wait(5)
    if p.p.returncode != 1:
        bad("fatal não saiu com 1")
    p = wa("codes", [{"at": 0, "do": "error", "code": c} for c in ("connect", "account_busy", "import_halted", "import_failed", "import_refused", "pair")])
    procs.append(p)
    p.until(lambda e: e.get("code") == "pair", 3)
    p.close()
    p = wa("install", None, "--install-fail", "download")
    procs.append(p)
    p.until(lambda e: False, 2)
    p.p.wait(5)

    Proc.watch = None
    for name, want, have in (("comandos", commands, set(answered)), ("eventos", events, types), ("códigos de erro", codes, errors), ("tipos de mensagem", KINDS, seen["kind"]), ("avisos de grupo", SYS, seen["sys"]), ("chamadas", OUTCOMES, seen["outcome"]), ("ro", RO, seen["ro"]), ("status", STATUS, seen["status"]),
                             ("tipos de conversa", {"user", "group", "self", "official"}, seen["chatkind"]),
                             ("traços", set("edited star fwd quote mentions reactions votes card expires_at media.gif media.animated media.wave media.thumb media.pages chat.marked chat.pin chat.archived chat.mute chat.fav chat.verified chat.unread".split()), seen["features"])):
        want = list(dict.fromkeys(want))
        report("whatsapp", name, want, have)


def report(who, name, want, have):
    miss = [str(w) for w in want if w not in have]
    print("%-9s %-24s %d/%d%s" % (who, name, len(want) - len(miss), len(want), "  falta: " + " ".join(miss) if miss else ""))
    for m in miss:
        bad(who, name, "não coberto:", m)


# ---------------------------------------------------------------- Slack

ROWS = lambda v, path: isinstance(v, list) and v or bad(path, "lista vazia")
USER = {"id": str, "name": str, "profile": {"display_name": str, "real_name": str}}
SMSG = {"ts": str, "text": str}
PAGED = {"response_metadata": {"next_cursor": str}}
CONV = {"id": str}
OK = {}


def shape():
    """método -> (parâmetros, forma mínima do body). $x vem de `known`."""
    J = json.dumps
    ref = {"channel": "C0ENG", "timestamp": "$ts"}
    box = lambda aid: J({"type": "message", "message_ts": aid, "channel_id": "C0BLOCKS", "is_ephemeral": False})
    return [
        ("auth.test", {}, {"url": str, "team": str, "user": str, "team_id": str, "user_id": str}), ("team.info", {}, {"team": {"id": str, "name": str, "domain": str, "icon": {"image_132": str, "image_88": str, "image_68": str}}}),
        ("users.list", {"limit": 200}, {"members": [USER], **PAGED}), ("users.info", {"user": "U0PRIYA"}, {"user": USER}), ("users.getPresence", {}, {"presence": str, "manual_away": bool}), ("users.getPresence", {"user": "U0PRIYA"}, {"presence": {"active", "away"}}),
        ("users.setPresence", {"presence": "away"}, OK), ("users.profile.set", {"profile": J({"status_text": "Almoço", "status_emoji": ":pizza:", "status_expiration": 0})}, {"profile": dict}), ("users.setPhoto", {"_file": "praia.jpg"}, {"profile": dict}),
        ("users.priority.list", {}, {"users": {"vip": [str]}}), ("users.priority.add", {"user": "U0NOAH"}, OK), ("users.priority.remove", {"user": "U0NOAH"}, OK), ("users.admin.inviteBulk", {"invites": J([{"email": "novo@acme.example", "type": "regular", "mode": "manual"}])}, {"invites": [{"email": str, "ok": bool}]}),
        ("users.admin.invite", {"email": "outro@acme.example"}, OK), ("bots.info", {"bot": "B0SHIP"}, {"bot": {"id": str, "name": str, "app_id": str, "icons": dict}}), ("apps.profile.get", {"app": "A0SHIP"}, {"app_profile": {"name": str, "icons": dict, "bot_user": {"id": str}}}),
        ("users.conversations", {"types": "public_channel,private_channel,mpim,im", "exclude_archived": False, "limit": 200}, {"channels": [CONV], **PAGED}), ("conversations.list", {"types": "public_channel", "limit": 1000}, {"channels": [{"id": str, "name": str}], **PAGED}),
        ("conversations.info", {"channel": "C0ENG", "include_num_members": True}, {"channel": {"id": str, "name": str, "last_read": str, "num_members": int}}), ("conversations.members", {"channel": "C0GENERAL", "limit": 200}, {"members": [str], **PAGED}), ("conversations.open", {"users": "U0GUEST", "return_im": True}, {"channel": {"id": str, "is_im": bool, "user": str}}),
        ("conversations.open", {"users": "U0GUEST,U0NOAH", "return_im": True}, {"channel": {"id": str, "is_mpim": bool}}), ("conversations.close", {"channel": "D0GUEST"}, OK), ("conversations.create", {"name": "novo-canal", "is_private": False}, {"channel": {"id": "$new"}}), ("conversations.rename", {"channel": "$new", "name": "outro-nome"}, {"channel": CONV}),
        ("conversations.setTopic", {"channel": "$new", "topic": "a"}, OK), ("conversations.setPurpose", {"channel": "$new", "purpose": "b"}, OK), ("conversations.invite", {"channel": "$new", "users": "U0PRIYA,U0NOAH"}, {"channel": CONV}), ("conversations.kick", {"channel": "$new", "user": "U0NOAH"}, OK),
        ("conversations.convertToPrivate", {"channel": "$new"}, OK), ("conversations.archive", {"channel": "$new"}, OK), ("conversations.unarchive", {"channel": "$new"}, OK), ("conversations.leave", {"channel": "$new"}, OK), ("conversations.delete", {"channel": "$new"}, OK), ("conversations.join", {"channel": "C10001"}, {"channel": CONV}),
        ("admin.roles.entity.listAssignments", {"entity_id": "C0GENERAL"}, {"role_assignments": [{"role_id": str, "users": [str]}]}), ("admin.roles.addAssignments", {"role_id": "Rl0A", "entity_id": "C0GENERAL", "entity_ids": "C0GENERAL", "user_ids": "U0PRIYA"}, OK), ("admin.roles.removeAssignments", {"role_id": "Rl0A", "entity_ids": "C0GENERAL", "user_ids": "U0PRIYA"}, OK),
        ("conversations.history", {"channel": "C0ENG", "limit": 60}, {"messages": [SMSG], "has_more": bool}), ("conversations.replies", {"channel": "C0HISTORY", "ts": "$long", "limit": 200}, {"messages": [SMSG], "has_more": bool, **PAGED}),
        ("chat.postMessage", {"channel": "C0ENG", "text": "oi https://acme.example/x", "blocks": J([{"type": "rich_text", "elements": []}])}, {"channel": str, "ts": "$ts", "message": {"user": str, "text": str}}), ("chat.postMessage", {"channel": "C0ENG", "thread_ts": "$ts", "text": "resposta", "reply_broadcast": True}, {"ts": str}),
        ("chat.update", {"channel": "C0ENG", "ts": "$ts", "text": "oi 2", "blocks": "[]"}, {"ts": str, "text": str}), ("chat.deleteAttachment", {"channel": "C0ENG", "ts": "$ts", "attachment": 1}, OK), ("chat.meMessage", {"channel": "C0ENG", "text": "dança"}, {"ts": str}), ("chat.command", {"channel": "C0ENG", "command": "/deploy", "disp": "/deploy", "text": "api"}, {"response": str}),
        ("chat.scheduleMessage", {"channel": "C0ENG", "text": "depois", "blocks": "[]", "post_at": str(CLOCK + 90000)}, {"scheduled_message_id": "$sched", "post_at": int}), ("chat.scheduledMessages.list", {"limit": 100}, {"scheduled_messages": [{"id": str, "channel_id": str, "post_at": int, "text": str}]}), ("chat.deleteScheduledMessage", {"channel": "C0ENG", "scheduled_message_id": "$sched"}, OK),
        ("chat.refreshUnfurl", {"channel": "C0BLOCKS", "ts": "$work", "entity_id": "Et0PLAT482"}, OK), ("chat.attachmentAction", {"payload": J({"actions": [{"name": "go", "value": "go", "type": "button"}], "attachment_id": "1", "callback_id": "deploy_42", "channel_id": "C0BLOCKS", "message_ts": "$legacy"}), "service_id": "B0SHIP", "client_token": "x"}, OK),
        ("blocks.actions", {"service_id": "B0SHIP", "service_team_id": "T0DEMO", "client_token": "x", "state": "{}", "container": box("$blocks"), "actions": J([{"action_id": "approve", "block_id": "a_0", "type": "button", "value": "yes"}])}, OK), ("blocks.actions", {"container": box("$blocks"), "actions": J([{"action_id": "open_modal", "block_id": "a_0", "type": "button", "value": "form"}])}, OK),
        ("reactions.add", {**ref, "name": "tada"}, OK), ("reactions.get", {**ref, "full": True}, {"message": {"user": str, "reactions": [{"name": str, "count": int, "users": [str]}]}}), ("reactions.remove", {**ref, "name": "tada"}, OK), ("pins.add", ref, OK), ("pins.list", {"channel": "C0ENG"}, {"items": [{"message": SMSG}]}), ("pins.remove", ref, OK),
        ("conversations.mark", {"channel": "C0ENG", "ts": "$ts"}, OK), ("subscriptions.thread.getView", {"limit": 10}, {"total_unread_replies": int, "has_more": bool, "threads": [{"root_msg": {"channel": str, "ts": str}, "latest_replies": [SMSG], "unread_replies": [SMSG]}]}), ("subscriptions.thread.mark", {"channel": "C0ENG", "thread_ts": "$ts", "ts": "$ts", "read": 1}, OK),
        ("subscriptions.thread.remove", {"channel": "C0ENG", "thread_ts": "$ts"}, OK), ("subscriptions.thread.add", {"channel": "C0ENG", "thread_ts": "$ts"}, OK), ("client.counts", {}, {k: [{"id": str, "last_read": str, "latest": str, "mention_count": int, "has_unreads": bool}] for k in ("channels", "ims", "mpims")} | {"threads": {"has_unreads": bool, "mention_count": int}, "activity_v2": dict}),
        ("client.userBoot", {}, {"is_open": [str], "prefs": dict, "team": {"prefs": dict, "plan": str, "date_create": int, "enterprise_id": str}}), ("users.channelSections.list", {}, {"channel_sections": [{"channel_section_id": str, "type": str, "name": str, "next_channel_section_id": str, "channel_ids_page": {"channel_ids": [str]}}]}), ("users.channelSections.create", {"name": "Nova", "emoji": "tada"}, {"channel_section_id": "$sec"}),
        ("users.channelSections.set", {"channel_section_id": "$sec", "next_channel_section_id": "L0LAB", "name": "Novíssima", "emoji": ""}, OK), ("users.channelSections.channels.bulkUpdate", {"insert": J([{"channel_section_id": "$sec", "channel_ids": ["C0ENG"]}]), "remove": "[]"}, OK), ("users.channelSections.delete", {"channel_section_id": "$sec"}, OK),
        ("stars.list", {"limit": 200}, {"items": [{"type": str}], **PAGED}), ("stars.add", {"channel": "C0FILES"}, OK), ("stars.remove", {"channel": "C0FILES"}, OK), ("stars.add", {"file": "F0PDF"}, OK), ("users.prefs.get", {}, {"prefs": {"all_notifications_prefs": str, "muted_channels": str, "frecency": str}}), ("users.prefs.get", {"prefs": "frecency"}, {"prefs": {"frecency": str}}), ("users.prefs.set", {"name": "muted_channels", "value": "C0ALERTS"}, OK),
        ("dnd.info", {}, {"snooze_enabled": bool, "dnd_enabled": bool, "next_dnd_start_ts": int, "next_dnd_end_ts": int}), ("dnd.teamInfo", {"users": "U0PRIYA,U0HANA"}, {"users": {"U0PRIYA": {"dnd_enabled": bool, "snooze_enabled": bool}}}), ("dnd.setSnooze", {"num_minutes": 30}, {"snooze_enabled": bool, "snooze_endtime": int}), ("dnd.endSnooze", {}, OK), ("dnd.endDnd", {}, OK),
        ("emoji.list", {}, {"emoji": {"partyparrot": str, "shipit": str}}), ("emoji.add", {"mode": "data", "name": "praia", "_file": "praia.jpg"}, OK), ("commands.list", {}, {"commands": [{"name": str, "type": str}]}), ("saved.list", {"limit": 100}, {"saved_items": [{"item_type": str, "item_id": str, "ts": str, "state": str}], **PAGED}), ("saved.add", {"item_type": "message", "item_id": "C0ENG", "ts": "$ts"}, OK),
        ("saved.delete", {"item_type": "message", "item_id": "C0ENG", "ts": "$ts"}, OK), ("reminders.add", {"text": "https://acme.slack.com/x", "time": CLOCK + 3600}, {"reminder": {"id": str}}), ("search.messages", {"query": "latency", "sort": "timestamp", "sort_dir": "desc", "count": 20, "page": 1, "highlight": True}, {"messages": {"total": int, "paging": {"pages": int}, "matches": [{"ts": str, "text": str, "channel": {"id": str}, "permalink": str}]}}),
        ("search.inline", {"query": "thanks", "channel": "C0HISTORY", "count": 20, "page": 1}, {"items": [{"ts": str}], "pagination": {"total_count": int}}), ("search.files", {"query": "launch", "sort": "timestamp", "count": 50, "page": 1}, {"files": {"total": int, "paging": {"pages": int}, "matches": [{"id": str, "name": str}]}}),
        ("activity.feed", {"types": "at_user,at_user_group,at_channel,at_everyone,keyword,unjoined_channel_mention,thread_v2,message_reaction,bot_dm_bundle,dm,internal_channel_invite,external_channel_invite", "mode": "chrono_v1", "limit": 200, "unread_only": False}, {"items": [{"is_unread": bool, "feed_ts": str, "key": str, "item": {"type": str}}], **PAGED}),
        ("activity.markRead", {"type": "dm", "key": "dm-D0DIEGO", "ts": "1", "feed_ts": "1"}, OK), ("activity.markUnread", {"entries": J([{"type": "dm", "key": "dm-D0DIEGO", "ts": "1", "feed_ts": "1"}])}, OK), ("files.list", {"count": 100, "page": 1}, {"files": [{"id": str}], "paging": {"pages": int}}), ("files.info", {"file": "F0STUB"}, {"file": {"id": str, "name": str, "url_private": str, "mimetype": str}}),
        ("files.getUploadURLExternal", {"filename": "nota.py", "length": 12, "snippet_type": "python"}, {"upload_url": "$up", "file_id": "$file"}), ("files.completeUploadExternal", {"files": J([{"id": "$file", "title": "Nota"}]), "channel_id": "C0ENG", "initial_comment": "segue"}, {"files": [{"id": str}]}), ("files.share", {"file": "F0PDF", "channel": "C0ENG"}, OK),
        ("admin.apps.requests.list", {"team_id": "T0DEMO", "app_ids": "A0POLLS", "limit": 1000, "reason": "x"}, {"app_requests": [{"id": str, "app": {"id": str, "name": str}, "scopes": [{"name": str, "token_type": str}]}]}), ("admin.apps.approve", {"team_id": "T0DEMO", "request_id": "Ar0REQ1", "reason": ""}, OK), ("admin.apps.restrict", {"team_id": "T0DEMO", "request_id": "Ar0REQ1", "reason": ""}, OK),
        ("chat.delete", {"channel": "C0ENG", "ts": "$ts"}, {"ts": str}), ("client.getWebSocketURL", {}, {"primary_websocket_url": str, "routing_context": str}), ("rtm.connect", {}, {"url": str}),
    ]


class Slack(Proc):
    n = 0

    def __init__(self, script=None, team="T0DEMO", *extra, **kw):
        super().__init__([str(HERE / "slack.py"), *extra], script, **kw)
        self.send(op="creds", token="xoxc-demo-" + team, cookie="xoxd-demo")

    def ask(self, **m):
        Slack.n += 1
        i = Slack.n
        self.send(id=i, **m)
        got = self.until(lambda e: e.get("id") == i and "progress" not in e)
        return got[-1] if got and got[-1].get("id") == i else {"ok": False, "error": "sem resposta"}

    def call(self, method, params=None, **kw):
        params = dict(params or {})
        f = params.pop("_file", None)
        if f:
            r = self.ask(op="multipart", method=method, fields=params, path=str(HERE / "media" / f), field="image", mime="image/jpeg")
        else:
            r = self.ask(op="call", method=method, params=params, **kw)
        return r.get("body") or r

    def open(self, **kw):
        self.send(op="ws_open", url="wss://wss-primary.slack.com/?token=x", **kw)
        self.until(lambda e: e.get("ws") == "msg" and e["data"].get("type") == "hello")


def slack():
    doc = (DOCS / "slack-core.md").read_text("utf-8")
    three = section(doc, "## 3.", "## 4.")
    methods = [m for m in dict.fromkeys(first_column(three)) if "." in m]
    methods += [m for m in ("client.getWebSocketURL", "rtm.connect") if m not in methods]
    ops = [o for o in first_column(section(doc, "### 1.2", "### 1.3")) if o != "op"]
    table = section(doc, "### 4.2", "### 4.3")
    prefix = "channel_section"
    events = [e for e in dict.fromkeys(first_column(table)) if not e.endswith("*")]
    quiet = re.findall(r"`([a-z_]+)`", section(doc, "### 1.7", "### 1.8").split("can ignore them:")[1].split("**[INV]**")[0])
    s = Slack()
    s.open()
    done, known = {"creds", "ws_open"}, {}
    h = {c: s.call("conversations.history", {"channel": c, "limit": 200})["messages"] for c in ("C0BLOCKS", "C0HISTORY", "C0LIFE", "C0FILES")}
    known["$long"] = next(m["ts"] for m in h["C0HISTORY"] if m.get("reply_count", 0) > 200)
    known["$work"] = next(m["ts"] for m in h["C0BLOCKS"] if any(a.get("work_object_entity") for a in m.get("attachments", [])))
    known["$legacy"] = next(m["ts"] for m in h["C0BLOCKS"] if any(a.get("callback_id") == "deploy_42" for a in m.get("attachments", [])))
    known["$blocks"] = next(m["ts"] for m in h["C0BLOCKS"] if m.get("text") == "Buttons")

    def fill(v):
        if isinstance(v, str):
            for k, x in known.items():
                v = v.replace(k, x)
        return v

    def learn(v, sh, path):
        if isinstance(sh, dict):
            return {k: learn(v.get(k) if isinstance(v, dict) else None, x, path) for k, x in sh.items()}
        if isinstance(sh, str) and sh.startswith("$"):
            if isinstance(v, str) and v:
                known[sh] = v
            return str
        return sh

    answered = set()
    for method, params, sh in shape():
        before = len(s.log)
        if method == "files.completeUploadExternal":
            r = s.ask(op="post_file", url=known["$up"], data="print('oi')\n", progress=True)
            if not r["ok"] or not any("progress" in e for e in s.log[before:]):
                bad("post_file:", r)
            done.add("post_file")
        b = s.call(method, {k: fill(v) for k, v in params.items()})
        if b.get("ok") is not True:
            bad(method, "respondeu", b)
            continue
        fit(b, learn(b, sh, method), method, strict=False)
        for k, x in sh.items():
            if isinstance(x, list) and isinstance(b.get(k), list) and not b[k]:
                bad(method, "lista vazia:", k)
        answered.add(method)
        s.drain(0.03)
    if s.call("search.messages", {"query": "latency", "highlight": True})["messages"]["matches"][0]["text"].count("\ue000") < 1:
        bad("busca sem marcas de destaque")

    def pages(method, key, params):
        out, cur, n = [], "", 0
        while True:
            b = s.call(method, {**params, **({"cursor": cur} if cur else {})})
            out += b[key]
            n += 1
            cur = b["response_metadata"]["next_cursor"]
            if not cur:
                return out, n
    paged = {"users.list": pages("users.list", "members", {"limit": 200}), "conversations.replies": pages("conversations.replies", "messages", {"channel": "C0HISTORY", "ts": known["$long"], "limit": 200}), "activity.feed": pages("activity.feed", "items", {"types": "at_user,dm,thread_v2,message_reaction,at_channel", "limit": 20}),
             "conversations.list": pages("conversations.list", "channels", {"limit": 20})}
    for k, (rows_, n) in paged.items():
        if n < 2:
            bad(k, "não pagina")
    first = s.call("conversations.history", {"channel": "C0HISTORY", "limit": 60})
    older = s.call("conversations.history", {"channel": "C0HISTORY", "limit": 60, "latest": first["messages"][-1]["ts"]})
    newer = s.call("conversations.history", {"channel": "C0HISTORY", "limit": 60, "oldest": older["messages"][0]["ts"]})
    if not first["has_more"] or [m["ts"] for m in newer["messages"]] != [m["ts"] for m in first["messages"]]:
        bad("histórico: páginas para trás e para a frente não casam")

    blocks, elements, inlines = set(), set(), set()
    def walk(v):
        if isinstance(v, dict):
            if isinstance(v.get("type"), str):
                (blocks if "block_id" in v else elements).add(v["type"])
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    walk(h["C0BLOCKS"])
    report("slack", "Block Kit", "header section context actions input divider image video file markdown table rich_text".split(), blocks)
    report("slack", "elementos e trechos", ("button workflow_button overflow static_select users_select conversations_select channels_select external_select multi_static_select multi_users_select multi_conversations_select multi_channels_select multi_external_select datepicker timepicker datetimepicker checkboxes radio_buttons "
                                             "plain_text_input email_text_input url_text_input number_input rich_text_input file_input rich_text_section rich_text_list rich_text_quote rich_text_preformatted text user channel usergroup broadcast emoji link date color").split(), elements)
    feed = {i["item"]["type"] for i in s.call("activity.feed", {"types": shape_types(), "limit": 1000})["items"]}
    report("slack", "tipos da Activity", shape_types().split(","), feed)
    modes = {f.get("mode") for m in h["C0FILES"] for f in m.get("files", [])}
    report("slack", "modos de arquivo", ["hosted", "snippet", "post", "external", "file_access", "tombstone", "hidden_by_limit"], modes)

    cache = TMP / "cache_home" / "bloody-chat-demo"
    files = [f for m in h["C0FILES"] for f in m.get("files", []) if f.get("url_private", "").startswith("https://files.slack.com")]
    for f in files:
        r = s.ask(op="download", url=f["url_private"], dest=str(cache / "files" / f["name"].replace("/", "_")), progress=True)
        if not r["ok"]:
            bad("download", f["name"], r)
    face = next(u for u in s.call("users.list", {"limit": 5})["members"])["profile"]["image_72"]
    r = s.ask(op="download", url=face, dest=str(cache / "face.png"), slack_images_only=True)
    r2 = s.ask(op="download", url=face, dest=str(cache / "face.png"), slack_images_only=True, reuse=True)
    if not (r["ok"] and r2.get("cached")):
        bad("download de retrato", r, r2)
    r = s.ask(op="download", url="https://a.slack-edge.com/production-standard-emoji-assets/14.0/google-large/1f389.png", dest=str(cache / "e.png"), slack_images_only=True)
    if not r["ok"]:
        bad("emoji padrão", r)
    for url, err in (("http://files.slack.com/x", "ValueError"), ("https://other.example/x.png", "ValueError"), ("https://ca.slack-edge.com/bloody-demo/nada.png", "http 404")):
        r = s.ask(op="download", url=url, dest=str(cache / "x"), slack_images_only=True)
        if r["ok"] or not r["error"].startswith(err):
            bad("download devia falhar:", url, r)
    done.add("download")
    video = next(f for f in files if f["mimetype"] == "video/mp4")
    r = s.ask(op="video_frame", url=video["url_private"], dest=str(cache / "frame.jpg"))
    done.add("video_frame")
    if not r["ok"] or not Path(r["path"]).stat().st_size:
        bad("video_frame", r)
    r = s.ask(op="stream", url=video["url_private"])
    req = urllib.request.Request(r["url"], headers={"Range": "bytes=0-99"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=5) as a:
        if a.status != 206 or len(a.read()) != 100:
            bad("stream sem Range")
    done.add("stream")
    up = s.call("files.getUploadURLExternal", {"filename": "grande.bin", "length": 5})
    (TMP / "grande.bin").write_bytes(b"x" * 3000000)
    s2 = Slack(speed=1)
    up = s2.call("files.getUploadURLExternal", {"filename": "grande.bin", "length": 3000000})
    s2.send(id="big", op="post_file", url=up["upload_url"], path=str(TMP / "grande.bin"), progress=True)
    s2.until(lambda e: "progress" in e)
    s2.send(op="cancel", target="big")
    r = s2.until(lambda e: e.get("id") == "big" and "ok" in e)[-1]
    if not r.get("cancelled"):
        bad("cancel", r)
    done.add("cancel")
    s2.close()
    done |= {"call", "multipart"}
    c = s.ask(op="login_challenge")["challenge"]
    if not re.fullmatch("[0-9a-f]{64}", c):
        bad("login_challenge", c)
    prof = TMP / "runtime_dir" / "bloody-chat-demo" / "webview" / "profile"
    out = subprocess.run([sys.executable, str(HERE / "login.py"), "--", str(prof), "", "en", "", "", "UA", c], env={**os.environ, "BLOODY_DEMO_LOGIN_WAIT": "0"}, stderr=subprocess.PIPE, text=True).stderr
    m = re.search(r"qml: SLACKQS-RESULT %s (\{.*\})" % c, out)
    ck = s.ask(op="read_cookie", db=str(prof / "Cookies"))
    if not m or not ck["ok"] or not ck["cookie"].startswith("xoxd-"):
        bad("login", out, ck)
    done |= {"login_challenge", "read_cookie"}
    if not s.ask(op="write_private", name="settings.json", text="{}")["ok"] or s.ask(op="write_private", name="../x", text="")["ok"]:
        bad("write_private")
    r = [s.ask(op="secret_lookup", team="T0DEMO"), s.ask(op="secret_store", team="T9NEW", label="x", secret="{}"), s.ask(op="secret_lookup", team="T9NEW"), s.ask(op="secret_clear", team="T9NEW"), s.ask(op="secret_lookup", team="T9NEW")]
    if [x["ok"] for x in r] != [True, True, True, True, False]:
        bad("chaveiro", r)
    fit(s.ask(op="sweep", dirs=[str(cache / "files")], cap_dir=str(cache / "files"), cap=10, days=30), {"id": int, "ok": bool, "deleted": int, "freed": int, "size": int}, "sweep")
    if s.ask(op="nada") != {"id": Slack.n, "ok": False, "error": "unknown op"}:
        bad("op desconhecida")
    done |= {"write_private", "secret_store", "secret_lookup", "secret_clear", "sweep"}
    s.send(op="ws_send", data={"id": 1, "type": "ping"})
    s.send(op="ws_send", data={"id": 2, "type": "presence_sub", "ids": ["U0PRIYA", "U0HANA"]})
    got = [e["data"].get("type") for e in s.drain() if e.get("ws") == "msg"]
    if "pong" not in got or "presence_change" not in got:
        bad("ws_send", got)
    s.send(op="ws_close")
    if not any(e.get("ws") == "closed" for e in s.drain()):
        bad("ws_close")
    done |= {"ws_send", "ws_close"}
    s.send(op="ws_open", url="wss://evil.example/")
    if (s.drain() or [{}])[-1].get("reason") != "connect: not a slack.com socket":
        bad("ws_open aceitou outro host")
    own = {e["data"]["type"] for e in s.log if e.get("ws") == "msg" and "type" in e["data"]}
    s.close()

    sections = ["channel_section_upserted", "channel_section_deleted", "channel_sections_channels_upserted", "channel_sections_channels_removed"]
    every = events + quiet + sections
    p = Slack([{"at": i, "do": "event", "type": t} for i, t in enumerate(every)])
    p.open()
    p.drain()
    made = {e["data"]["type"]: e["data"] for e in p.log if e.get("ws") == "msg"}
    p.close()
    need = {"message": {"channel": str, "user": str, "ts": str}, "reaction_added": {"user": str, "reaction": str, "item": {"channel": str, "ts": str}, "item_user": str}, "reaction_removed": {"user": str, "reaction": str, "item": {"channel": str, "ts": str}}, "presence_change": {"users": [str], "presence": str}, "user_typing": {"channel": str, "user": str},
            **{k + "_marked": {"channel": str, "ts": str, "unread_count_display": int, "mention_count_display": int} for k in ("channel", "group", "im", "mpim")}, "dnd_updated_user": {"user": str, "dnd_status": dict}, "pref_change": {"name": str, "value": str}, "team_pref_change": {"name": str}, "channel_rename": {"channel": {"id": str, "name": str}}, "group_rename": {"channel": {"id": str, "name": str}},
            **{k: {"channel": str} for k in "im_open mpim_open group_open im_close mpim_close group_close channel_left group_left channel_archive group_archive channel_unarchive group_unarchive channel_deleted group_deleted".split()}, **{k: {"user": USER} for k in ("user_change", "user_status_changed", "user_profile_changed", "team_join")}, "user_invalidated": {"user": {"id": str}},
            "pin_added": {"channel_id": str}, "pin_removed": {"channel_id": str}, "star_added": {"item": dict}, "star_removed": {"item": dict}, "search_frecency": {"value": str}}
    for t, sh in need.items():
        if t in made:
            fit(made[t], sh, "ws " + t, strict=False)
    q = Slack([{"at": i, "do": "event", "type": t} for i, t in enumerate(every)])
    q.open(quiet=quiet)
    q.drain()
    if any(e["data"].get("type") in quiet for e in q.log if e.get("ws") == "msg"):
        bad("quiet não filtrou")
    q.close()

    flow = Slack([{"at": i, "team": "T0DEMO", **x} for i, x in enumerate([
        {"do": "message", "channel": "general", "user": "priya", "text": "Olá <!here>"}, {"do": "message", "channel": "D0DIEGO", "text": "dm"}, {"do": "message", "channel": "general", "user": "U0NOAH", "text": "no fio", "thread": "last", "broadcast": True}, {"do": "message", "channel": "general", "user": "U0SHIP", "text": "só você", "ephemeral": True}, {"do": "burst", "channel": "general", "count": 3}, {"do": "edit", "channel": "general", "text": "x"},
        {"do": "delete", "channel": "general"}, {"do": "react", "channel": "C0ENG", "user": "U0PRIYA", "name": "tada"}, {"do": "typing", "channel": "general", "user": "U0PRIYA"}, {"do": "presence", "user": "U0PRIYA", "presence": "away"}, {"do": "status", "user": "U0PRIYA", "text": "Almoço", "emoji": ":pizza:"}, {"do": "dnd", "user": "U0PRIYA"}, {"do": "read_elsewhere", "channel": "general"}, {"do": "goodbye"},
        {"do": "emit", "event": {"ws": "msg", "data": {"type": "hello"}}}, {"do": "fail", "method": "chat.postMessage", "error": "msg_too_long"}, {"do": "fail", "method": "chat.postMessage", "mode": "network"}, {"do": "fail", "method": "chat.postMessage", "mode": "ratelimited"}, {"do": "fail", "method": "chat.postMessage", "mode": "http"}, {"do": "slow", "method": "auth.test", "ms": 100}, {"do": "drop", "method": "team.info"}, {"do": "disconnect"}])])
    flow.open()
    flow.drain()
    subs = [e["data"].get("subtype") for e in flow.log if e.get("ws") == "msg" and e["data"].get("type") == "message"]
    report("slack", "subtipos no socket", ["message_changed", "message_deleted", "message_replied", "thread_broadcast"], subs)
    if flow.log[-1] != {"ws": "closed", "reason": "closed"}:
        bad("disconnect não fechou o socket")
    r = [flow.call("chat.postMessage", {"channel": "C0ENG", "text": "x"}) for _ in range(5)]
    if [x.get("error", "") for x in r[:1] + r[2:]] != ["msg_too_long", "ratelimited", "http 502", ""] or not r[1].get("uncertain"):
        bad("falhas do roteiro:", r)
    flow.close()

    side = Slack(None, "T0SIDE")
    side.open()
    if side.call("auth.test").get("team_id") != "T0SIDE" or not side.call("users.conversations", {"types": "public_channel,private_channel,mpim,im"})["channels"]:
        bad("segundo workspace")
    for m in ("client.counts", "client.userBoot", "activity.feed", "subscriptions.thread.getView", "commands.list", "emoji.list", "saved.list"):
        if not side.call(m, {"types": "dm"}).get("ok"):
            bad("segundo workspace:", m)
    if side.call("nada.disso").get("error") != "unknown_method":
        bad("método desconhecido")
    side.send(op="creds", token="", cookie="")
    if side.call("auth.test").get("error") != "not_authed":
        bad("sem credenciais devia dar not_authed")
    side.close()

    report("slack", "operações", ops, done)
    report("slack", "métodos", methods, answered)
    report("slack", "eventos tratados", events, made)
    report("slack", "eventos ignorados", quiet, made)
    report("slack", "channel_section*", sections, made)
    notes.append("eventos vindos das próprias ações: %d tipos" % len(own))


def shape_types():
    return next(p["types"] for m, p, _ in shape() if m == "activity.feed")


# ---------------------------------------------------------------- volume, repetição, tamanho

def same(name, run):
    a, b = run(0), run(1)
    if a != b:
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        bad(name, "não é determinístico na linha", i, json.dumps(a[i:i + 1])[:200], json.dumps(b[i:i + 1])[:200])
    print("%-9s %-24s %s" % ("os dois", "mesma saída: " + name, "sim" if a == b else "NÃO"))


def rest():
    samples = {"whatsapp": [], "slack": []}
    for f in sorted((HERE / "scripts").glob("*.jsonl")):
        samples["whatsapp" if f.name.startswith("wa") else "slack"].append(f)

    def run_wa(i):
        d = TMP / "same"
        shutil.rmtree(d, ignore_errors=True)
        p = wa("same", None, "--account", "personal", "--auto-reply", *sum((["--script", str(f)] for f in samples["whatsapp"] if "falhas" not in f.name), []))
        p.until(lambda e: e.get("t") == "state" and e["state"] == "ready")
        p.drain(0.4)
        jid = [e for e in p.log if e["t"] == "chats"][-1]["chats"][0]["jid"]
        for c in ({"c": "send", "chat": jid, "text": "oi"}, {"c": "stickers"}, {"c": "history", "chat": jid}):
            p.send(**c)
            p.drain(0.2)
        p.close()
        return p.log

    def run_slack(i):
        p = Slack(None, "T0DEMO", "--auto-reply", *sum((["--script", str(f)] for f in samples["slack"] if "falhas" not in f.name), []))
        Slack.n = 0
        p.open()
        p.drain(0.4)
        p.call("chat.postMessage", {"channel": "D0DIEGO", "text": "oi"})
        p.drain(0.2)
        p.call("client.counts")
        p.close()
        return p.log

    same("whatsapp", run_wa)
    same("slack", run_slack)
    for f in samples["whatsapp"] + samples["slack"]:
        p = wa("sample-" + f.stem, None, "--script", str(f)) if f in samples["whatsapp"] else Slack(None, "T0DEMO", "--script", str(f))
        if f in samples["slack"]:
            p.open()
        p.drain(0.6)
        p.close()
        print("%-9s %-24s %d linhas" % ("roteiro", f.name, len(p.log)))

    t = time.monotonic()
    p = wa("bulk", None, "--account", "personal", "--bulk-chats", "200", "--bulk-messages", "10000", "--bulk-people", "10000")
    p.until(lambda e: e.get("t") == "state" and e["state"] == "ready", 30)
    boot = time.monotonic() - t
    p.drain()
    big = 0
    rows_ = [e for e in p.log if e["t"] == "chats" and e["full"]][0]["chats"]
    for c in rows_:
        p.send(c="history", chat=c["jid"], limit=10000)
        e = p.until(lambda e: e.get("t") == "history")[-1]
        big = max(big, len(e["msgs"]))
    p.send(c="contacts")
    people = len(p.until(lambda e: e.get("t") == "contacts")[-1]["contacts"])
    p.close()
    print("%-9s %-24s %d conversas, %d mensagens em uma, %d contatos, pronto em %.1f s" % ("whatsapp", "volume", len(rows_), big, people, boot))
    if big < 10000 or people < 10000:
        bad("volume do whatsapp", big, people)

    t = time.monotonic()
    p = Slack(None, "T0DEMO", "--bulk-chats", "200", "--bulk-messages", "10000", "--bulk-people", "10000")
    p.call("auth.test")
    boot = time.monotonic() - t
    n, latest = 0, ""
    while True:
        b = p.call("conversations.history", {"channel": "C2000000", "limit": 1000, **({"latest": latest} if latest else {})})
        n += len(b["messages"])
        latest = b["messages"][-1]["ts"]
        if not b["has_more"]:
            break
    people, cur = 0, ""
    while True:
        b = p.call("users.list", {"limit": 1000, "cursor": cur})
        people += len(b["members"])
        cur = b["response_metadata"]["next_cursor"]
        if not cur:
            break
    p.close()
    print("%-9s %-24s %d mensagens em uma, %d pessoas, pronto em %.1f s" % ("slack", "volume", n, people, boot))
    if n < 10000 or people < 10000:
        bad("volume do slack", n, people)
    size = sum(f.stat().st_size for f in (HERE / "media").rglob("*") if f.is_file())
    print("%-9s %-24s %.2f MB" % ("mídia", "tamanho", size / 1e6))
    if size > 5e6:
        bad("mídia passa de 5 MB")


def main():
    try:
        for part in (whatsapp, slack, rest):
            if len(sys.argv) < 2 or part.__name__ in sys.argv[1:]:
                part()
    except (IndexError, KeyError, StopIteration, LookupError) as e:
        bad("a checagem parou:", type(e).__name__, e, "linha", e.__traceback__.tb_next.tb_lineno)
        for p in Proc.all:
            bad("stderr:", b"".join(p.err).decode()[-600:]) if p.err else None
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    for n in notes:
        print(n)
    uniq = list(dict.fromkeys(problems))
    print("\n%d problema(s)" % len(uniq))
    for x in uniq[:60]:
        print(" -", x)
    sys.exit(bool(uniq))


if __name__ == "__main__":
    main()
