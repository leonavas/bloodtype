#!/usr/bin/env python3
"""Bridge falso do WhatsApp: mesmo protocolo do rustzap (perfil omawhats), com contas inventadas."""

import base64
import hashlib
import json
import os
import shutil
import sys
import time
from bisect import insort
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import dexter
import wa_data
from common import MEDIA, Faults, Loop, arguments, digest, env, flag, log, read_script, write_line

META = {**json.loads((MEDIA / "meta.json").read_text()), **json.loads((MEDIA / "dexter/meta.json").read_text())}
HISTORY_LIMIT, MAX_PINNED, FOREVER = 60, 3, -1
SYSTEM_X = ("system", "call", "poll", "view_once", "contact", "event")
UNACCENT = str.maketrans("áàâãäéêèëíìîïóòôõöúùûüçñ", "aaaaaeeeeiiiiooooouuuucn")
INLINE = {"image": ("image/jpeg", "image/png"), "video": ("video/mp4", "video/3gpp"), "ptt": ("audio/ogg",), "sticker": ("image/webp",),
          "audio": ("audio/mpeg", "audio/mp4", "audio/aac", "audio/ogg", "audio/amr", "audio/x-m4a")}
EXT = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "video/mp4": "mp4", "video/3gpp": "3gp", "audio/ogg": "ogg", "audio/mpeg": "mp3", "audio/mp4": "m4a",
       "application/pdf": "pdf", "text/csv": "csv", "text/plain": "txt"}
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif", ".mp4": "video/mp4", ".3gp": "video/3gpp", ".ogg": "audio/ogg",
        ".oga": "audio/ogg", ".opus": "audio/ogg", ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".aac": "audio/aac", ".pdf": "application/pdf", ".csv": "text/csv", ".txt": "text/plain"}
LOCAL = {"chats", "history", "unread", "read", "search", "media_list", "msg_info", "contacts", "starred", "typing", "presence", "play", "pause", "resume", "seek", "speed", "stop", "notify", "chat_action", "sticker_fav"}
NEEDS_LINE = {"send", "react", "vote", "edit", "delete_msgs", "star", "send_file", "send_sticker", "forward", "set_name", "set_about", "set_photo", "logout", "chat_action", "sticker_fav"}


def fold(s):
    return s.lower().translate(UNACCENT)


def ascii_lower(s):
    return "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in s)


def digits_of(s):
    return "".join(c for c in s or "" if c in "0123456789")


def safe(s):
    for c in "@.:/":
        s = s.replace(c, "_")
    return s


def cut(s, n):
    return s if len(s.encode()) <= n else s.encode()[:n].decode("utf-8", "ignore")


def first_url(text):
    return next((w.rstrip(".,;:!?)") for w in text.split() if w.startswith(("http://", "https://"))), "")


def has_link(text):
    t = ascii_lower(text)
    return "http://" in t or "https://" in t or "www." in t


def qr_rows(code):
    """Aparência de QR (marcadores e ruído estável); não é legível por um telefone."""
    n = 53
    bits = "".join(digest(code, i) for i in range(12))
    grid = [[int(bits[(y * n + x) % len(bits)], 16) & 1 for x in range(n)] for y in range(n)]
    for oy, ox in ((0, 0), (0, n - 7), (n - 7, 0)):
        for y in range(-1, 8):
            for x in range(-1, 8):
                if 0 <= oy + y < n and 0 <= ox + x < n:
                    ring = max(abs(y - 3), abs(x - 3))
                    grid[oy + y][ox + x] = int(ring != 2 and ring < 4)
    for i in range(8, n - 8):
        grid[6][i] = grid[i][6] = 1 - i % 2
    return ["".join(map(str, row)) for row in grid]


class Bridge:
    def __init__(self, opt, loop):
        self.opt, self.loop = opt, loop
        self.data, self.cache = Path(opt.data).resolve(), Path(opt.cache).resolve()
        self.media, self.avatars = self.cache / "media", self.data / "avatars"
        for d in (self.data, self.cache, self.media, self.avatars, self.cache / "stickers"):
            d.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.account = self.pick_account()
        self.faults = Faults()
        self.count = 0
        self.connected = self.dirty_timer = self.full = False
        self.paired = not opt.pairing and not (self.data / "demo-unpaired").exists()
        self.dirty = set()
        self.sent = {}
        self.chats, self.people, self.index = {}, {}, {}
        self.names, self.keys = {}, {}
        self.files_free = 0.0
        self.play = None
        self.speed_now, self.ticker = 1.0, 0
        self.pair_round = 0
        self.seed()

    def pick_account(self):
        name = self.opt.account
        mark = self.data / "demo-account"
        if not name and mark.exists():
            name = mark.read_text().strip()
        if not name:
            hint = str(self.data).lower()
            name = "work" if "work" in hint or "trabalho" in hint else "personal"
        if name not in wa_data.BUILD:
            sys.exit("conta desconhecida: " + name)
        return name

    # ------------------------------------------------------------ saída

    def emit(self, t, /, **fields):
        text = json.dumps({"t": t, **fields}, ensure_ascii=False, separators=(",", ":"))
        for raw, esc in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"), ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
            text = text.replace(raw, esc)
        write_line(text)

    def fail(self, code, text="demo: falha pedida pelo roteiro", **extra):
        self.emit("error", code=code, text=text, **extra)

    def state(self, name, me=False):
        self.emit("state", state=name, **({"me": self.me_info()} if me else {}))

    def me_info(self):
        return dict(self.info)

    # ------------------------------------------------------------ dados

    def new_id(self):
        self.count += 1
        return "3EB0%06X%s" % (self.count, digest(self.opt.seed, self.account, self.count)[:12].upper())

    def seed(self):
        now = int(self.loop.now())
        a = self.src = (dexter if self.opt.cast else wa_data).BUILD[self.account]()
        self.info, self.me, self.about = a.info, a.me, a.about
        self.older_left = {}
        for key, p in a.people.items():
            self.names[key] = p["jid"]
            self.people[p["jid"]] = {**p, "key": key}
        jid = self.jid_of
        for i, c in enumerate(a.chats):
            group = c["kind"] == "group"
            chat = {"jid": c["jid"], "kind": c["kind"], "group_name": c.get("name", ""), "unread": c["unread"], "marked": c.get("marked", False), "pin": now - 10 * 86400 + c["pin"] if c.get("pin") else 0,
                    "archived": c.get("archived", False), "mute": now + c["mute"] if c.get("mute", 0) > 0 else c.get("mute", 0), "fav": c.get("fav", 0), "ro": c.get("ro", ""), "msgs": [], "cleared": 0,
                    "last_ts": now - 86400 * 30, "ephemeral": c.get("ephemeral", 0), "about": c.get("about", ""), "photo": c.get("photo", "") if group else "", "announce": c.get("announce", False), "locked": False,
                    "members": [jid(m) for m in c.get("members", [])], "admins": {jid(m) for m in c.get("admins", ())}, "owner": jid(c.get("owner") or c["admins"][0]) if group and c.get("admins") else "", "created": now - 86400 * 40}
            self.chats[chat["jid"]] = chat
            if group:
                self.names[c["key"]] = self.names[c["name"].lower()] = chat["jid"]
            for m in c["msgs"]:
                self.put(self.from_spec(chat, m, now), quiet=True)
            if c["key"] in a.older:
                self.older_left[chat["jid"]] = a.older[c["key"]]
        self.fav_stickers = {self.sticker_hash(n): MEDIA / n for n in a.favorites}
        self.bulk(now)

    def bulk(self, now):
        o, r = self.opt, self.loop.rnd
        def name(i):
            return "%s %s %d" % (wa_data.FIRST[i % 20], wa_data.LAST[i // 20 % 20], i)
        for i in range(o.bulk_people):
            j = "55209200%05d@s.whatsapp.net" % i
            self.people[j] = {"jid": j, "key": j, "name": name(i), "push": "", "photo": "", "about": ""}
        for i in range(max(o.bulk_chats, 1 if o.bulk_messages else 0)):
            j = "55209100%05d@s.whatsapp.net" % i
            self.people[j] = {"jid": j, "key": j, "name": name(i), "push": "", "photo": "p_" + r.choice(("caio", "dora", "enzo", "yara", "sofia", "igor")) if i % 3 == 0 else "", "about": ""}
            chat = self.ensure_chat(j)
            self.names["bulk%d" % i] = j
            total = o.bulk_messages if i == 0 and o.bulk_messages else 1 + i % 3
            step = 60 if i == 0 else 3600
            for k in range(total):
                text = r.choice(wa_data.FILLER)
                mine = r.random() < 0.4
                self.put({"chat": j, "id": self.new_id(), "sender": self.me if mine else j, "ts": now - 120 - i * 40 - (total - k) * step, "kind": "text", "text": text % k if "%d" in text else text, "status": 3}, quiet=True)
            chat["unread"] = 0 if i % 5 else i % 4

    def from_spec(self, chat, s, now):
        ts = now - s["ago"]
        m = {"chat": chat["jid"], "id": self.new_id(), "sender": self.jid_of(s["who"]), "ts": ts, "kind": s["kind"], "text": s["text"], "status": s.get("status", 3)}
        for k in ("edited", "star", "fwd", "card"):
            if s.get(k):
                m[k] = s[k]
        if s.get("key"):
            self.keys[(chat["jid"], s["key"])] = m["id"]
        if s.get("ref"):
            m["quote"] = self.keys.get((chat["jid"], s["ref"]), s["ref"])
        if s.get("reactions"):
            m["reactions"] = {self.jid_of(w): (e, ts + 60) for w, e in s["reactions"].items()}
        if s.get("expires"):
            m["expires_at"] = now + s["expires"]
        kind, x = s["kind"], None
        if kind == "system":
            t, value, people = s["sys"]
            x = {"sys": {"type": t}}
            if value is not None:
                x["sys"]["value"] = value
            m["people"] = [self.jid_of(p) for p in people]
        elif kind == "poll":
            x = {"poll": {"options": s["poll"][0], "multi": s["poll"][1]}}
            m["votes"] = {self.jid_of(w): (v, ts + 90 + i) for i, (w, v) in enumerate(s.get("votes", {}).items())}
        elif kind == "event":
            e = dict(s["event"])
            start = now + e.pop("in")
            x = {"event": {**e, "start": start, "end": start + e.pop("for")}}
            x["event"].pop("for", None)
        elif kind == "call":
            x = {"call": {"video": False, **s["call"], "id": digest("call", m["id"])[:24].upper()}}
        elif kind == "view_once":
            x = {"of": s["of"]}
        elif kind == "contact":
            x = {"contacts": s["contacts"]}
        elif kind in ("location", "live_location"):
            x = {"loc": s["loc"]}
        elif kind == "invite":
            x = {"invite": s["invite"]}
        elif s.get("link"):
            url, title, desc, image = s["link"]
            x = {"link": {"url": url, "title": title, "desc": desc}}
            if image:
                x["link"].update(image=str(self.place(m, "link", image)), w=META[image]["w"], h=META[image]["h"])
                x["thumb"] = str(self.place(m, "x", image[:-4] + ".t.jpg"))
        if s.get("asset"):
            if kind in ("location", "invite"):
                x["thumb"] = str(self.place(m, "x", s["asset"][:-4] + ".t.jpg"))
            else:
                m["media"] = self.media_of(s.get("media_kind") or kind, s["asset"], s.get("name"))
        if x:
            m["x"] = x
        return m

    def media_of(self, kind, asset, name=None):
        info = META[asset]
        md = {"kind": {"ptt": "audio", "gif": "video"}.get(kind, kind), "mime": info["mime"], "asset": asset, "size": (MEDIA / asset).stat().st_size}
        for k in ("w", "h", "secs", "wave", "animated", "pages"):
            if k in info:
                md[k] = info[k]
        if kind == "ptt":
            md["ptt"] = True
        elif "wave" in md:
            del md["wave"]
        if kind == "gif":
            md["gif"] = True
        if kind == "document":
            md["name"] = name or asset
            if asset.endswith(".pdf"):
                md["w"], md["h"] = 480, 270
        return md

    def jid_of(self, ref):
        if ref in self.names:
            return self.names[ref]
        low = str(ref).lower()
        return self.names.get(low, ref)

    def place(self, m, what, asset):
        dst = self.media / ("%s.%s.jpg" % (safe(m["chat"] + "_" + m["id"]), what))
        self.copy(MEDIA / asset, dst)
        return dst

    @staticmethod
    def copy(src, dst):
        if not dst.exists():
            tmp = dst.with_name(dst.name + ".tmp")
            shutil.copyfile(src, tmp)
            os.chmod(tmp, 0o600)
            os.replace(tmp, dst)

    def media_file(self, m):
        mime = m["media"].get("mime", "").split(";")[0]
        return self.media / ("%s.%s" % (safe(m["chat"] + "_" + m["id"]), EXT.get(mime, "bin")))

    def ensure_chat(self, jid, **extra):
        if jid not in self.chats:
            if jid not in self.people:
                self.people[jid] = {"jid": jid, "key": jid, "name": "", "push": "", "photo": "", "about": ""}
            self.chats[jid] = {"jid": jid, "kind": "self" if jid == self.me else "user", "group_name": "", "unread": 0, "marked": False, "pin": 0, "archived": False, "mute": 0, "fav": 0, "ro": "", "msgs": [], "cleared": 0,
                               "last_ts": int(self.loop.now()), "ephemeral": 0, "about": "", "photo": "", "announce": False, "locked": False, "members": [], "admins": set(), "owner": "", "created": 0, **extra}
        return self.chats[jid]

    def put(self, m, quiet=False):
        chat = self.ensure_chat(m["chat"])
        old = self.index.get((m["chat"], m["id"]))
        if old is None:
            insort(chat["msgs"], m, key=lambda x: (x["ts"], x["id"]))
        self.index[(m["chat"], m["id"])] = m
        chat["last_ts"] = max(chat["last_ts"], m["ts"]) if chat["msgs"][:-1] else m["ts"]
        if m.get("expires_at"):
            self.loop.at(m["expires_at"] - self.loop.now(), lambda: self.expire(m), background=True)
        if not quiet:
            self.touch(m["chat"])

    def get(self, chat, id):
        return self.index.get((chat, id))

    def drop(self, chat, ids):
        ids = set(ids)
        c = self.chats[chat]
        c["msgs"] = [m for m in c["msgs"] if m["id"] not in ids]
        for i in ids:
            self.index.pop((chat, i), None)
        self.touch(chat)

    def expire(self, m):
        if self.get(m["chat"], m["id"]) is not m:
            return
        if m["expires_at"] > self.loop.now():
            self.loop.at(m["expires_at"] - self.loop.now(), lambda: self.expire(m), background=True)
            return
        if self.play and self.play["id"] == m["id"]:
            self.play = None
        self.chats[m["chat"]]["cleared"] = 1
        self.drop(m["chat"], [m["id"]])
        self.emit("removed", chat=m["chat"], ids=[m["id"]], expired=True)

    # ------------------------------------------------------------ nomes

    def saved(self, jid):
        p = self.people.get(jid, {})
        return p.get("name") or p.get("business") or ""

    def sender_name(self, jid):
        if jid == self.me:
            return ""
        p = self.people.get(jid, {})
        if self.saved(jid):
            return self.saved(jid)
        if p.get("push"):
            return "~" + p["push"]
        return "+" + jid.split("@")[0] if jid.endswith("@s.whatsapp.net") else ""

    def mentions(self, text):
        out, seen, i = [], set(), 0
        while (i := text.find("@", i)) >= 0:
            j = i + 1
            while j < len(text) and text[j].isdigit():
                j += 1
            user = text[i + 1:j]
            if text[i + 1:i + 4] == "all" and not text[i + 4:i + 5].isalnum() and not text[max(0, i - 1):i].isalnum():
                user, j = "all", i + 4
            if user and user not in seen and (user == "all" or len(user) >= 5):
                seen.add(user)
                jid = user + "@s.whatsapp.net"
                if user == "all":
                    out.append({"user": "all", "jid": "", "name": "", "all": True})
                elif jid == self.me or user == self.info["lid"].split("@")[0]:
                    out.append({"user": user, "jid": self.me, "name": self.info["name"], "me": True})
                else:
                    out.append({"user": user, "jid": jid, "name": self.sender_name(jid)})
            i = max(j, i + 1)
        return out

    def with_mentions(self, text):
        for m in self.mentions(text):
            if m["name"]:
                text = text.replace("@" + m["user"], "@" + m["name"])
        return text

    # ------------------------------------------------------------ objetos do contrato

    def x_of(self, m):
        x = m.get("x")
        if x and m["kind"] == "system" and m.get("people"):
            return {"sys": {**x["sys"], "people": [{"jid": j, "name": self.sender_name(j)} for j in m["people"]]}}
        return x

    def msg(self, m):
        out = {"chat": m["chat"], "id": m["id"], "sender": m["sender"], "name": self.sender_name(m["sender"]), "from_me": m["sender"] == self.me, "ts": m["ts"], "kind": m["kind"], "status": m["status"]}
        for k in ("expires_at", "text", "edited", "fwd", "star", "card"):
            if m.get(k):
                out[k] = m[k]
        q = self.get(m["chat"], m["quote"]) if m.get("quote") else None
        if q:
            text = q.get("text", "")
            if q["kind"] == "contact" and not text:
                text = q["x"]["contacts"][0]["name"]
            quote = {"id": q["id"], "from": q["sender"], "name": self.sender_name(q["sender"]), "kind": q["kind"]}
            if text:
                quote["text"] = self.with_mentions(text)
            thumb = self.media / ("%s.%s.jpg" % (safe(q["chat"] + "_" + q["id"]), "thumb" if q.get("media") else "x"))
            if thumb.exists() or (q.get("media") and self.fill(q).get("thumb") and thumb.exists()):
                quote["thumb"] = str(thumb)
            out["quote"] = quote
        ms = self.mentions(m.get("text", ""))
        if ms:
            out["mentions"] = ms
        if m.get("reactions"):
            tally = {}
            for who, (emoji, ts) in sorted(m["reactions"].items(), key=lambda kv: kv[1][1]):
                r = tally.setdefault(emoji, {"emoji": emoji, "count": 0, "by": []})
                r["count"] += 1
                if who == self.me:
                    r["mine"] = True
                r["by"].append({"jid": who, "name": self.sender_name(who)})
            out["reactions"] = sorted(tally.values(), key=lambda r: -r["count"])
        if m["kind"] == "poll" and any(v for v, _ in m.get("votes", {}).values()):
            votes = [{"count": 0} for _ in m["x"]["poll"]["options"]]
            for who, (picked, _) in sorted(m["votes"].items(), key=lambda kv: kv[1][1]):
                for k in picked:
                    v = votes[k]
                    v["count"] += 1
                    if who == self.me:
                        v["mine"] = True
                    v.setdefault("by", []).append({"jid": who, "name": self.sender_name(who)})
            out["votes"] = votes
        if m.get("media"):
            out["media"] = self.fill(m)
        x = self.x_of(m)
        if x:
            out["x"] = x
        return out

    def fill(self, m):
        md = {k: v for k, v in m["media"].items() if k not in ("asset", "lost", "thumb_src") and v}
        f = self.media_file(m)
        if f.exists():
            md["file"] = str(f)
        asset = m["media"].get("asset", "")
        if md["kind"] in ("image", "video", "ptv", "document"):
            frame = self.media / (safe(m["chat"] + "_" + m["id"]) + ".frame.jpg")
            small = MEDIA / (asset.rsplit(".", 1)[0] + ".t.jpg")
            if frame.exists():
                md["thumb"] = str(frame)
            elif asset and small.exists():
                md["thumb"] = str(self.place(m, "thumb", str(small.relative_to(MEDIA))))
            elif m["media"].get("thumb_src"):
                md["thumb"] = str(self.place(m, "thumb", Path(m["media"]["thumb_src"])))
        return md

    def chat_row(self, c):
        jid = c["jid"]
        p = self.people.get(jid, {})
        out = {"jid": jid, "name": "", "kind": c["kind"], "ts": c["last_ts"], "unread": c["unread"]}
        if c["kind"] == "group":
            out["name"] = c["group_name"]
        elif c["kind"] == "official":
            out["name"], out["verified"] = "WhatsApp", True
        elif c["kind"] == "user":
            out["name"] = self.saved(jid) or (p.get("push", "") if jid.endswith("@bot") else "")
            if p.get("verified"):
                out["verified"] = True
        if jid.endswith("@s.whatsapp.net"):
            out["phone"] = jid.split("@")[0]
        mute = 0 if 0 < c["mute"] < self.loop.now() else c["mute"]
        for k, v in (("marked", c["marked"]), ("pin", c["pin"]), ("archived", c["archived"]), ("mute", mute), ("fav", c["fav"]), ("ro", c["ro"])):
            if v:
                out[k] = v
        if c["msgs"]:
            m = c["msgs"][-1]
            mine = m["sender"] == self.me
            out["ts"] = m["ts"]
            last = {"id": m["id"], "from_me": mine, "status": m["status"], "kind": m["kind"]}
            if m.get("expires_at"):
                last["expires_at"] = m["expires_at"]
            if m.get("text"):
                last["text"] = cut(self.with_mentions(m["text"]), 300)
            if c["kind"] == "group" and not mine:
                last["who"] = self.sender_name(m["sender"])
            md = m.get("media") or {}
            if md.get("secs"):
                last["secs"] = md["secs"]
            if m["kind"] == "document":
                last["file"] = md["name"]
            if m["kind"] in SYSTEM_X and m.get("x"):
                last["x"] = self.x_of(m)
            out["last"] = {k: v for k, v in last.items() if v != "" or k in ("id", "kind")}
        return out

    # ------------------------------------------------------------ lista de conversas

    def touch(self, jid):
        self.dirty.add(jid)
        if not self.dirty_timer:
            self.dirty_timer = True
            self.loop.at(0.3, self.flush_tick)

    def flush_tick(self):
        self.dirty_timer = False
        self.flush()

    def flush(self):
        full, self.full = self.full, False
        visible = self.chats if self.paired else {}
        if full:
            self.sent = {}
        jids = visible if full else [j for j in self.dirty]
        self.dirty = set()
        changed, gone = [], []
        for j in jids:
            c = visible.get(j)
            if c and (c["msgs"] or c["cleared"]):
                row = self.chat_row(c)
                js = json.dumps(row, sort_keys=True)
                if self.sent.get(j) != js:
                    self.sent[j] = js
                    changed.append(row)
            elif self.sent.pop(j, None):
                gone.append(j)
        changed.sort(key=lambda r: (-r.get("pin", 0), -r["ts"]))
        if full or changed or gone:
            self.emit("chats", full=full, chats=changed, gone=gone)

    # ------------------------------------------------------------ vida

    def start(self):
        if self.opt.install or self.opt.install_fail:
            self.emit("install", state="start")
            self.loop.at(1.5, self.installed)
        else:
            self.boot()

    def installed(self):
        if self.opt.install_fail:
            self.emit("install", state="failed", error=self.opt.install_fail)
            os._exit(1)
        self.emit("install", state="done")
        self.boot()

    def boot(self):
        self.state("starting")
        self.full = True
        self.loop.at(0.05, self.flush)
        for step in self.steps(True):
            self.loop.at(step["at"], lambda s=step: self.do(s), scripted=step["at"])
        if self.paired:
            self.state("connecting", me=True)
            self.loop.at(self.loop.net(3), self.ready)
        else:
            self.pairing()

    def steps(self, from_start):
        return [s for s in self.opt.steps if (s.get("when") == "start") == from_start and s.get("account", self.account) == self.account]

    def ready(self, sync=False):
        first = not getattr(self, "was_ready", False)
        self.was_ready = self.connected = True
        self.state("ready", me=True)
        self.emit("offline_sync", total=0, done=False)
        self.emit("offline_sync", total=0, done=True)
        self.do_avatar({"chat": self.me})
        if sync:
            self.full = True
            for i, p in enumerate((5, 20, 45, 70, 90, 100)):
                self.loop.at(0.25 * (i + 1), lambda p=p: self.sync(p))
        if first:
            for step in self.steps(False):
                self.loop.at(step["at"], lambda s=step: self.do(s), scripted=step["at"])

    def sync(self, progress):
        self.emit("sync", progress=progress, type="initial_bootstrap" if progress < 50 else "recent")
        if progress in (20, 100):
            self.full = progress == 20
            for j in self.chats:
                self.dirty.add(j)
            self.flush()

    def pairing(self):
        self.state("pairing")
        self.pair_round += 1
        round_ = self.pair_round
        for i in range(self.opt.qr_codes):
            self.loop.at(i * 20 if i == 0 else 60 + (i - 1) * 20, lambda i=i: self.qr(round_, i), background=True)
        self.loop.at(60 + (self.opt.qr_codes - 1) * 20, lambda: self.qr_timeout(round_), background=True)
        if self.opt.pair_after >= 0:
            self.loop.at(self.opt.pair_after, lambda: self.pair_done(round_), background=True)

    def qr(self, round_, i):
        if not self.paired and round_ == self.pair_round:
            code = "2@demo-%s" % digest(self.opt.seed, round_, i)
            self.emit("qr", code=code, rows=qr_rows(code), timeout=60 if i == 0 else 20)

    def qr_timeout(self, round_):
        if not self.paired and round_ == self.pair_round:
            self.state("qr_timeout")
            self.pairing()

    def pair_done(self, round_=None):
        if self.paired or (round_ and round_ != self.pair_round):
            return
        self.paired = True
        (self.data / "demo-unpaired").unlink(missing_ok=True)
        self.state("paired", me=True)
        self.loop.at(0.8, lambda: self.ready(sync=True))

    def logged_out(self):
        (self.data / "demo-unpaired").touch()
        for d in (self.avatars, self.media):
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(mode=0o700)
        self.state("logged_out")
        os._exit(0)

    # ------------------------------------------------------------ comandos

    def handle(self, c):
        name = c.get("c")
        fn = getattr(self, "do_" + str(name), None)
        if not fn:
            return
        fault = self.faults.take(name)
        delay = 0.004 if name in LOCAL else self.loop.net()
        if fault:
            if fault["mode"] == "drop":
                return
            delay += fault.get("ms", 0) / 1000
            c["_fail"] = fault["mode"] == "error"
        if not self.connected and name in NEEDS_LINE:
            c["_fail"] = True
        self.loop.at(delay, lambda: fn(c))

    def do_chats(self, c):
        self.full = True
        self.flush()

    def do_history(self, c):
        limit = c.get("limit") or 0
        limit = limit if limit > 0 else HISTORY_LIMIT
        ms = self.chats.get(c.get("chat"), {"msgs": []})["msgs"]
        before, bid = c.get("before") or 0, c.get("before_id") or ""
        if before > 0:
            ms = [m for m in ms if (m["ts"], m["id"]) < (before, bid)]
        self.emit("history", chat=c.get("chat", ""), msgs=[self.msg(m) for m in ms[-limit:]], more=len(ms) > limit, page=before > 0)

    def do_older(self, c):
        chat = c.get("chat", "")
        ms = self.chats.get(chat, {"msgs": []})["msgs"]
        if not ms or not self.connected or c.get("_fail"):
            self.emit("older", chat=chat, asked=False)
            return
        self.emit("older", chat=chat, asked=True)
        self.loop.at(1.0, lambda: self.older_arrived(chat))

    def older_arrived(self, chat):
        if self.older_left.get(chat, 0) > 0 and self.chats[chat]["msgs"]:
            self.older_left[chat] -= 1
            first = self.chats[chat]["msgs"][0]["ts"]
            who = [j for j in self.chats[chat]["members"] if j != self.me] or [chat]
            r = self.loop.rnd
            for i in range(50):
                text = r.choice(wa_data.FILLER)
                self.put({"chat": chat, "id": self.new_id(), "sender": self.me if i % 4 == 0 else who[i % len(who)], "ts": first - (50 - i) * 5400, "kind": "text", "text": text % i if "%d" in text else text, "status": 3}, quiet=True)
        self.emit("refresh", chat=chat, older=True)

    def do_unread(self, c):
        chat = self.chats.get(c.get("chat"), {"msgs": [], "unread": 0})
        n = min(chat["unread"], c.get("limit") or 0)
        ms = [m for m in chat["msgs"] if m["sender"] != self.me and not (m["kind"] == "call" and m["x"]["call"]["outcome"] != "missed")]
        self.emit("unread", chat=c.get("chat", ""), msgs=[self.msg(m) for m in ms[-n:]] if n > 0 else [])

    def blocked(self, jid):
        ro = self.chats.get(jid, {}).get("ro")
        if ro:
            self.fail("read_only_" + ro, "")
        return bool(ro)

    def sending(self, jid, m):
        chat = self.ensure_chat(jid)
        chat["archived"], chat["cleared"] = False, 0
        if chat["ephemeral"]:
            m["expires_at"] = m["ts"] + chat["ephemeral"]
        self.put(m)
        self.emit_msg(m)
        self.flush()

    def outgoing(self, jid, kind, text="", **extra):
        return {"chat": jid, "id": self.new_id(), "sender": self.me, "ts": int(self.loop.now()), "kind": kind, "text": text, "status": 0, **extra}

    def emit_msg(self, m, **extra):
        self.emit("message", msg=self.msg(m), **extra)

    def deliver(self, m, code="send", bad=False):
        def server():
            if bad or not self.connected:
                self.status(m, -1)
                self.fail(code, "" if bad else "websocket not connected")
                return
            self.status(m, 1)
            self.receipts(m)
        self.loop.at(self.loop.net(2), server)

    def receipts(self, m):
        chat = self.chats[m["chat"]]
        m.setdefault("receipts", {})
        if chat["kind"] in ("self", "official"):
            self.loop.at(0.4, lambda: self.status(m, 3))
            return
        others = [j for j in chat["members"] if j != self.me] or [m["chat"]]
        def got(jid, what):
            now = int(self.loop.now())
            r = m["receipts"].setdefault(jid, {"delivered": 0, "read": 0, "played": 0})
            r["delivered"] = r["delivered"] or now
            if what == "read":
                r["read"] = r["read"] or now
            everyone = sum(1 for x in m["receipts"].values() if x["read"]) >= len(others)
            self.status(m, 3 if everyone else 2)
        for i, j in enumerate(others):
            self.loop.at(0.5 + i * 0.35, lambda j=j: got(j, "delivered"))
            self.loop.at(2.0 + i * 0.8, lambda j=j: got(j, "read"))
        if self.opt.auto_reply and m["kind"] == "text":
            j = others[0]
            self.loop.at(2.6, lambda: self.typing(m["chat"], j, "composing"))
            self.loop.at(5.0, lambda: self.typing(m["chat"], j, "paused"))
            self.loop.at(5.0, lambda: self.incoming({"chat": m["chat"], "from": j, "text": self.loop.rnd.choice(wa_data.FILLER[:10])}))

    def status(self, m, n):
        m["status"] = n if n < 0 else max(m["status"], n)
        self.touch(m["chat"])
        self.emit("status", chat=m["chat"], ids=[m["id"]], status=n)

    def do_send(self, c):
        text, jid = (c.get("text") or "").strip(), c.get("chat") or ""
        if not text or "@" not in jid or self.blocked(jid):
            return
        m = self.outgoing(jid, "text", text)
        if c.get("reply") and self.get(jid, c["reply"]):
            m["quote"] = c["reply"]
        p = c.get("preview")
        if p and p.get("url") and p["url"] in text and (p.get("title") or p.get("desc")):
            m["x"] = {"link": {k: p.get(k, "") for k in ("url", "title", "desc")}}
            img = Path(p.get("image") or "")
            if img.name.startswith("preview_") and img.parent == self.media and img.exists():
                m["x"]["link"].update(image=str(self.place(m, "link", img)), w=p.get("w", 0), h=p.get("h", 0))
                m["x"]["thumb"] = str(self.place(m, "x", img))
        self.sending(jid, m)
        self.deliver(m, bad=c.get("_fail"))

    def do_link_preview(self, c):
        url = c.get("text") or ""
        host = url.split("//", 1)[-1].split("/")[0].lower()
        if c.get("_fail") or not url.startswith(("http://", "https://")) or "." not in host or host.replace(".", "").isdigit() or "sem-preview" in url:
            self.emit("link_preview", url=url)
            return
        photo = ("praia.jpg", "montanha.jpg", "cafe.jpg", "plantas.jpg")[int(digest(url)[:2], 16) % 4]
        dst = self.media / ("preview_%s.jpg" % digest(url)[:24])
        self.copy(MEDIA / photo, dst)
        self.emit("link_preview", url=url, preview={"url": url, "title": "Página de " + host, "desc": "Prévia inventada para demonstração.", "image": str(dst), "w": META[photo]["w"], "h": META[photo]["h"]})

    def set_reaction(self, m, who, emoji):
        rs = m.setdefault("reactions", {})
        rs.pop(who, None)
        if emoji:
            rs[who] = (emoji, self.loop.now())

    def do_react(self, c):
        m = self.get(c.get("chat"), c.get("id"))
        if not m:
            return
        old = m.get("reactions", {}).get(self.me, ("",))[0]
        self.set_reaction(m, self.me, c.get("text") or "")
        self.emit_msg(m)
        if c.get("_fail"):
            self.loop.at(self.loop.net(2), lambda: (self.set_reaction(m, self.me, old), self.emit_msg(m), self.fail("react")))

    def do_vote(self, c):
        m = self.get(c.get("chat"), c.get("id"))
        if not m or m["kind"] != "poll":
            return
        names = m["x"]["poll"]["options"]
        old = m.setdefault("votes", {}).get(self.me)
        m["votes"][self.me] = ([names.index(o) for o in c.get("options") or [] if o in names], self.loop.now())
        self.emit_msg(m)
        def undo():
            m["votes"].pop(self.me, None)
            if old:
                m["votes"][self.me] = old
            self.emit_msg(m)
            self.fail("vote")
        if c.get("_fail"):
            self.loop.at(self.loop.net(2), undo)

    def do_edit(self, c):
        m, text = self.get(c.get("chat"), c.get("id")), (c.get("text") or "").strip()
        if not m or not text or m["sender"] != self.me or m["kind"] not in ("text", "image", "video", "gif", "document"):
            return
        old = m["text"], m.get("edited", False)
        m["text"], m["edited"] = text, True
        self.emit_msg(m)
        self.touch(m["chat"])
        def undo():
            m["text"], m["edited"] = old
            self.emit_msg(m)
            self.touch(m["chat"])
            self.fail("edit")
        if c.get("_fail"):
            self.loop.at(self.loop.net(2), undo)

    def revoke(self, m):
        m["kind"], m["text"] = "revoked", ""
        for k in ("x", "edited", "card", "media", "reactions", "votes", "receipts"):
            m.pop(k, None)
        self.touch(m["chat"])

    def do_delete_msgs(self, c):
        chat, ids = c.get("chat"), c.get("ids") or []
        if chat not in self.chats:
            return
        if not c.get("everyone"):
            if ids:
                self.drop(chat, ids)
                self.emit("removed", chat=chat, ids=ids)
                self.flush()
            if c.get("_fail"):
                self.fail("delete_for_me")
            return
        for i in ids:
            m = self.get(chat, i)
            if m and m["sender"] == self.me:
                if c.get("_fail"):
                    self.emit_msg(m)
                    self.fail("revoke")
                else:
                    self.revoke(m)
                    self.emit_msg(m)

    def do_star(self, c):
        for i in c.get("ids") or []:
            m = self.get(c.get("chat"), i)
            if m:
                m["star"] = c.get("action") != "unstar"
                self.emit_msg(m)
        if c.get("_fail"):
            self.fail("star")

    def do_send_file(self, c):
        jid, path = c.get("chat") or "", Path(c.get("path") or "")
        if "@" not in jid or not c.get("path") or self.blocked(jid):
            return
        if not path.is_file():
            self.fail("send_file", "open %s: no such file or directory" % path)
            return
        mime, kind = MIME.get(path.suffix.lower(), "application/octet-stream"), c.get("kind")
        if mime not in INLINE.get(kind, ()):
            kind = "document"
        caption = (c.get("caption") or "").strip()
        apart = kind in ("audio", "ptt", "sticker")
        md = {"kind": "audio" if kind == "ptt" else kind, "mime": "audio/ogg; codecs=opus" if kind == "ptt" else mime}
        if kind == "ptt":
            md["ptt"] = True
        if kind == "document":
            md["name"] = c.get("name") or path.name
        m = self.outgoing(jid, kind, "" if apart else caption, media=md)
        if c.get("reply") and self.get(jid, c["reply"]):
            m["quote"] = c["reply"]
        self.copy(path, self.media_file(m))
        self.sending(jid, m)
        size = path.stat().st_size
        def uploaded():
            if c.get("temp"):
                path.unlink(missing_ok=True)
            if c.get("_fail") or not self.connected:
                self.status(m, -1)
                self.fail("send_file")
                return
            md["size"] = size
            self.measure(kind, md, self.media_file(m))
            self.emit_msg(m)
            self.deliver(m, "send_file")
            if apart and caption:
                self.loop.at(self.loop.net(2.5), lambda: self.do_send({"chat": jid, "text": caption}))
        self.files_free = max(self.files_free, self.loop.elapsed()) + 0.25 + min(size / 4e6, 4)
        self.loop.at(self.files_free - self.loop.elapsed(), uploaded)

    def measure(self, kind, md, path):
        known = next((v for k, v in META.items() if (MEDIA / k).stat().st_size == md["size"]), {})
        for k in ("w", "h", "secs", "wave"):
            if k in known and (k != "wave" or kind == "ptt"):
                md[k] = known[k]
        if kind == "sticker":
            md["w"] = md["h"] = 512
        if kind == "image":
            md["thumb_src"] = str(path)
            if "w" not in md:
                size = picture_size(path)
                if size:
                    md["w"], md["h"] = size
        if kind in ("audio", "ptt"):
            md.setdefault("secs", max(1, md["size"] // (2500 if kind == "ptt" else 16000)))
            if kind == "ptt":
                raw = hashlib.shake_256(path.read_bytes()).digest(64)
                md.setdefault("wave", [20 + b * 80 // 255 for b in raw])

    def do_read(self, c, patch=False):
        chat = self.chats.get(c.get("chat"))
        if chat and (chat["unread"] or chat["marked"]):
            chat["unread"], chat["marked"] = 0, False
            self.touch(chat["jid"])

    def do_chat_action(self, c):
        chat, act = self.chats.get(c.get("chat")), c.get("action")
        if not chat:
            return
        keys = ("pin", "archived", "mute", "unread", "marked", "fav")
        old = {k: chat[k] for k in keys}
        now = int(self.loop.now())
        code = {"archive": "archive", "unarchive": "archive", "pin": "pin", "unpin": "pin", "unread": "unread", "mute": "mute", "unmute": "mute", "favorite": "favorite", "unfavorite": "favorite", "clear": "clear", "delete": "delete_chat", "read": ""}.get(act)
        if code is None:
            return
        if act == "archive":
            chat.update(archived=True, pin=0)
        elif act == "unarchive":
            chat["archived"] = False
        elif act == "pin":
            if sum(1 for x in self.chats.values() if x["pin"] and x is not chat) >= MAX_PINNED:
                self.fail("pin_limit", "")
                return
            chat["pin"] = now
        elif act == "unpin":
            chat["pin"] = 0
        elif act == "read":
            self.do_read(c)
        elif act == "unread":
            chat.update(marked=True, unread=max(1, chat["unread"]))
        elif act == "mute":
            chat["mute"] = now + c["secs"] if c.get("secs", 0) > 0 else FOREVER
        elif act == "unmute":
            chat["mute"] = 0
        elif act == "favorite":
            chat["fav"] = max(x["fav"] for x in self.chats.values()) + 1
        elif act == "unfavorite":
            chat["fav"] = 0
        elif act in ("clear", "delete"):
            self.forget(chat, act == "delete")
        self.dirty.add(chat["jid"])
        self.flush()
        if c.get("_fail") and code:
            def undo():
                self.fail(code)
                if act not in ("clear", "delete"):
                    chat.update(old)
                    self.dirty.add(chat["jid"])
                    self.flush()
            self.loop.at(self.loop.net(2), undo)

    def forget(self, chat, deleted):
        had = bool(chat["msgs"])
        self.drop(chat["jid"], [m["id"] for m in chat["msgs"]])
        chat.update(unread=0, marked=False)
        if deleted:
            chat.update(pin=0, archived=False, cleared=0)
        elif had:
            chat["cleared"] = int(self.loop.now())
        if had:
            self.emit("cleared", chat=chat["jid"], deleted=deleted)

    def do_search(self, c):
        q, chat = (c.get("text") or "").strip(), c.get("chat") or ""
        out = {"query": q, "chat": chat, "contacts": [], "messages": []}
        if q:
            low = ascii_lower(q)
            pool = self.chats.get(chat, {"msgs": []})["msgs"] if chat else [m for ch in self.chats.values() for m in ch["msgs"]]
            hits = [m for m in pool if m["kind"] not in ("revoked", "system") and low in ascii_lower(m.get("text", ""))]
            hits.sort(key=lambda m: -m["ts"])
            out["messages"] = [self.msg(m) for m in hits[:200 if chat else 60]]
        if q and not chat:
            lq, ds = fold(q), digits_of(q)
            found = [p for p in self.contacts() if p["jid"] not in self.chats and (lq in fold(p["name"]) or (len(ds) >= 3 and ds in p["phone"]))]
            out["contacts"] = [{k: p[k] for k in ("jid", "name", "phone")} for p in found[:30]]
            if not q.strip("0123456789+-() ") and 10 <= len(ds) <= 15:
                ds = "55" + ds if len(ds) <= 11 else ds
                j = ds + "@s.whatsapp.net"
                out["number"] = {"jid": j, "phone": ds, "exists": j in self.people or ds[-1] != "0"}
        self.emit("search", **out)

    def do_media_list(self, c):
        kind = c.get("kind") or ""
        test, top = {"docs": (lambda m: m["kind"] == "document", 300), "links": (lambda m: m["kind"] == "text" and has_link(m["text"]), 300)}.get(kind, (lambda m: m["kind"] in ("image", "video", "gif"), 400))
        ms = [m for m in reversed(self.chats.get(c.get("chat"), {"msgs": []})["msgs"]) if test(m)][:top]
        self.emit("media_list", chat=c.get("chat", ""), kind=kind, msgs=[self.msg(m) for m in ms])

    def do_msg_info(self, c):
        chat, m = self.chats.get(c.get("chat")), self.get(c.get("chat"), c.get("id"))
        out = {"chat": c.get("chat", ""), "id": c.get("id", ""), "receipts": []}
        if chat and chat["members"]:
            out["others"] = len([j for j in chat["members"] if j != self.me])
        if m and m["sender"] == self.me:
            if "receipts" not in m and m["status"] >= 2:
                others = [j for j in chat["members"] if j != self.me] or [m["chat"]]
                m["receipts"] = {j: {"delivered": m["ts"] + 2 + i, "read": m["ts"] + 40 + i * 35 if m["status"] >= 3 else 0, "played": m["ts"] + 90 + i if m["status"] == 4 else 0} for i, j in enumerate(others)}
            rows = [{"jid": j, "name": self.sender_name(j), **r} for j, r in m.get("receipts", {}).items()]
            out["receipts"] = sorted(rows, key=lambda r: (-r["played"], -r["read"], -r["delivered"]))
        self.emit("msg_info", **out)

    def contacts(self):
        ps = [{"jid": p["jid"], "name": self.saved(p["jid"]), "phone": p["jid"].split("@")[0], "push": p.get("push", "")} for p in self.people.values()
              if p["jid"].endswith("@s.whatsapp.net") and self.saved(p["jid"]) and p["jid"] not in (self.me, "0@s.whatsapp.net")]
        return sorted(ps, key=lambda p: fold(p["name"]))

    def do_contacts(self, c):
        self.emit("contacts", contacts=self.contacts())

    def do_starred(self, c):
        ms = sorted((m for ch in self.chats.values() for m in ch["msgs"] if m.get("star")), key=lambda m: -m["ts"])
        self.emit("starred", msgs=[self.msg(m) for m in ms[:300]])

    def do_profile(self, c):
        jid = c.get("chat") or ""
        if "@" not in jid:
            return
        chat = self.chats.get(jid, {"msgs": [], "members": [], "kind": "user"})
        ms = chat["msgs"]
        kinds = [m["media"]["kind"] for m in ms if m.get("media")]
        p = {"chat": jid, "counts": {"media": kinds.count("image") + kinds.count("video"), "docs": kinds.count("document"), "links": sum(1 for m in ms if has_link(m.get("text", "")))},
             "starred": sum(1 for m in ms if m.get("star"))}
        who = self.people.get(jid, {})
        if chat["kind"] == "official":
            p.update(name="WhatsApp", official=True)
        elif jid.endswith("@g.us"):
            if c.get("_fail") or not ms and jid not in self.chats:
                self.emit("profile", **p, error="info query returned status 403: forbidden")
                self.do_photo(jid)
                return
            members = [{"jid": j, "name": self.saved(j), "phone": j.split("@")[0], "admin": j in chat["admins"], "me": j == self.me, **({"push": self.people[j]["push"]} if self.people[j].get("push") else {})} for j in chat["members"]]
            members.sort(key=lambda m: (not m["me"], not m["admin"], not m["name"], fold(m["name"] + m.get("push", ""))))
            p.update(group=True, name=chat["group_name"], about=chat["about"], created=chat["created"], announce=chat["announce"], locked=chat["locked"], members=members, admin=self.me in chat["admins"])
            if chat["owner"]:
                p["owner"] = self.sender_name(chat["owner"])
        else:
            biz = who.get("business", "")
            info = getattr(self.src, "biz", {}).get(who.get("key"))
            common = [{"jid": g["jid"], "name": g["group_name"]} for g in self.chats.values() if g["kind"] == "group" and g["ro"] != "left" and any(m["sender"] == jid for m in g["msgs"])]
            p.update(push=who.get("push", ""), saved=who.get("name", ""), about=self.about if jid == self.me else who.get("about", ""), self=jid == self.me, business=biz, biz=bool(biz), common=sorted(common, key=lambda g: g["name"]) or None)
            if self.saved(jid):
                p["name"] = self.saved(jid)
            if jid.endswith("@s.whatsapp.net"):
                p["phone"] = jid.split("@")[0]
            if info:
                p.update(info)
        self.emit("profile", **p)
        self.do_photo(jid, c.get("_fail"))

    def photo_of(self, jid):
        return self.chats[jid]["photo"] if jid in self.chats and jid.endswith("@g.us") else self.people.get(jid, {}).get("photo", "")

    def do_photo(self, jid, bad=False):
        photo = self.photo_of(jid)
        out = {"chat": jid, "path": ""}
        if bad:
            out["error"] = "photo"
        elif photo:
            src = Path(photo) if photo.startswith("/") else MEDIA / (photo + ".jpg")
            name = "photo_%s_" % safe(jid)
            dst = self.media / ("%s%d.jpg" % (name, int(digest(src)[:8], 16)))
            for old in self.media.glob(name + "*.jpg"):
                if old != dst:
                    old.unlink()
            self.copy(src, dst)
            out["path"] = str(dst)
        self.loop.at(self.loop.net(2), lambda: self.emit("photo", **out))

    def do_set_name(self, c):
        name = (c.get("text") or "").strip()
        if not name or len(name) > 25 or c.get("_fail"):
            self.fail("set_name", "invalid name")
            return
        self.info["name"] = name
        self.emit("me", me=self.me_info(), name=name)

    def do_set_about(self, c):
        about = (c.get("text") or "").strip()
        if not about or len(about) > 139 or c.get("_fail"):
            self.fail("set_about", "invalid about")
            return
        self.about = about
        self.emit("about", about=about)

    def do_set_photo(self, c):
        path = c.get("text") or ""
        if c.get("_fail") or path and not Path(path).is_file():
            self.fail("set_photo", "stat %s: no such file or directory" % path)
            return
        me = self.people[self.me]
        me["photo"] = ""
        if path:
            dst = self.data / "demo-photo.jpg"
            shutil.copyfile(path, dst)
            me["photo"] = str(dst)
            for old in self.media.glob("photo_%s_*.jpg" % safe(self.me)):
                old.unlink()
        self.do_photo(self.me)
        self.loop.at(self.loop.net(2), lambda: self.emit("photo_set", removed=not path))
        self.loop.at(self.loop.net(4), lambda: self.do_avatar({"chat": self.me}, force=True))

    def do_avatar(self, c, force=False):
        jid = c.get("chat") or ""
        if c.get("_fail"):
            return
        pic, none = self.avatars / (safe(jid) + ".jpg"), self.avatars / (safe(jid) + ".none")
        photo = self.photo_of(jid)
        if not photo or jid == "0@s.whatsapp.net":
            pic.unlink(missing_ok=True)
            none.touch(mode=0o600)
            self.emit("avatar", jid=jid, path="")
            return
        if pic.exists() and not force:
            self.emit("avatar", jid=jid, path=str(pic))
            return
        if not self.connected:
            self.loop.at(1, lambda: self.do_avatar(c, force), background=True)
            return
        none.unlink(missing_ok=True)
        pic.unlink(missing_ok=True)
        self.copy(Path(photo) if photo.startswith("/") else MEDIA / (photo + ".t.jpg"), pic)
        self.emit("avatar", jid=jid, path=str(pic), changed=force)

    def do_subscribe(self, c):
        jid = c.get("chat") or ""
        if jid.endswith("@s.whatsapp.net") and self.connected and jid in self.people and jid != self.me:
            self.presence(jid, int(digest(jid)[:2], 16) % 3 == 0)

    def presence(self, jid, online, last_seen=True):
        extra = {} if online or not last_seen else {"last_seen": int(self.loop.now()) - 60 * (3 + int(digest(jid)[:2], 16))}
        self.emit("presence", jid=jid, online=online, **extra)

    def do_typing(self, c):
        pass

    def do_presence(self, c):
        self.online = c.get("state") == "available"

    @staticmethod
    def sticker_hash(asset):
        return base64.b64encode(hashlib.sha256((MEDIA / asset).read_bytes()).digest()).decode()

    def sticker_path(self, hash_, src):
        dst = self.cache / "stickers" / (hash_.replace("/", "_").replace("+", "-").rstrip("=") + ".webp")
        self.copy(src, dst)
        return dst

    def sticker_of(self, chat, id):
        m = self.get(chat, id)
        if not m or m["kind"] != "sticker":
            return None
        src = MEDIA / m["media"]["asset"] if m["media"].get("asset") else self.media_file(m)
        return base64.b64encode(hashlib.sha256(src.read_bytes()).digest()).decode(), src, m["media"]

    def do_sticker_fav(self, c):
        s = self.sticker_of(c.get("chat"), c.get("id"))
        if not s:
            return
        def answer():
            self.emit("sticker_fav", chat=c["chat"], id=c["id"], fav=s[0] in self.fav_stickers)
        had = s[0] in self.fav_stickers
        want = {"favorite": True, "unfavorite": False}.get(c.get("action"), had)
        def set_to(on):
            self.fav_stickers.pop(s[0], None)
            if on:
                self.fav_stickers[s[0]] = s[1]
        set_to(want)
        answer()
        if c.get("_fail") and want != had:
            self.loop.at(self.loop.net(2), lambda: (self.fail("sticker_fav"), set_to(had), answer()))

    def do_stickers(self, c):
        out = [{"hash": h, "path": str(self.sticker_path(h, p)), "fav": True} for h, p in self.fav_stickers.items()]
        seen = set(self.fav_stickers)
        ms = sorted((m for ch in self.chats.values() for m in ch["msgs"] if m["kind"] == "sticker" and not m.get("expires_at")), key=lambda m: -m["ts"])
        for m in ms[:120]:
            h, src, _ = self.sticker_of(m["chat"], m["id"])
            if h not in seen and len(seen) < 40 + len(self.fav_stickers):
                seen.add(h)
                out.append({"chat": m["chat"], "id": m["id"], "path": str(self.sticker_path(h, src))})
        self.emit("stickers", stickers=out)

    def do_send_sticker(self, c):
        jid = c.get("chat") or ""
        if "@" not in jid or self.blocked(jid):
            return
        md = src = None
        if c.get("id"):
            s = self.sticker_of(c.get("from"), c["id"])
            if s:
                src, md = s[1], {k: v for k, v in s[2].items() if k != "thumb_src"}
        elif c.get("name") in self.fav_stickers:
            src = self.fav_stickers[c["name"]]
            md = {"kind": "sticker", "mime": "image/webp", "w": 512, "h": 512, "size": src.stat().st_size, **({"asset": src.name} if src.parent == MEDIA else {})}
        if not md:
            self.fail("sticker", "")
            return
        m = self.outgoing(jid, "sticker", media=md)
        if c.get("reply") and self.get(jid, c["reply"]):
            m["quote"] = c["reply"]
        self.copy(src, self.media_file(m))
        self.sending(jid, m)
        self.deliver(m, bad=c.get("_fail"))

    def do_forward(self, c):
        src = [self.get(c.get("chat"), i) for i in c.get("ids") or []]
        good = sorted((m for m in src if m and not m.get("card") and (m.get("media") or m["kind"] == "text" and m["text"])), key=lambda m: m["ts"])
        if len(good) < len(src):
            self.fail("forward_some", "")
        for jid in c.get("to") or []:
            if not good or "@" not in jid or self.blocked(jid):
                continue
            for o in good:
                m = self.outgoing(jid, o["kind"], o["text"], fwd=o.get("fwd", 0) + 1)
                if o.get("media"):
                    m["media"] = dict(o["media"])
                    if self.media_file(o).exists():
                        self.copy(self.media_file(o), self.media_file(m))
                self.put(m)
                self.emit_msg(m)
                self.deliver(m, "forward", c.get("_fail"))

    def do_chat_subs(self, c):
        subs = {}
        for jid, chat in self.chats.items():
            if chat["kind"] == "group" and chat["ro"] != "left":
                names = [(self.people[j]["name"].split(" ")[0] or self.people[j].get("business") or "+" + j.split("@")[0]) for j in chat["members"] if j != self.me]
                subs[jid] = ", ".join(sorted(names, key=fold)[:30] + (["\0you"] if self.me in chat["members"] else []))
            elif chat["kind"] == "user" and self.people[jid].get("about"):
                subs[jid] = self.people[jid]["about"]
        self.emit("chat_subs", subs=subs)

    def do_download(self, c):
        chat, id, auto = c.get("chat") or "", c.get("id") or "", bool(c.get("auto"))
        m = self.get(chat, id)
        lost = not m or not m.get("media") or c.get("_fail") or m["media"].get("lost") or not self.connected
        if lost:
            self.emit("media", chat=chat, id=id, **({"skipped": True} if auto else {"error": "unavailable"}))
            return
        md = m["media"]
        f = self.media_file(m)
        def done():
            if self.get(chat, id) is not m or not m.get("media"):
                return
            if md.get("asset"):
                self.copy(MEDIA / md["asset"], f)
            self.emit("media", chat=chat, id=id, path=str(f))
            poster = md.get("asset", "").rsplit(".", 1)[0] + ".f.jpg"
            frame = self.media / (safe(chat + "_" + id) + ".frame.jpg")
            if md["kind"] in ("video", "ptv") and not frame.exists() and (MEDIA / poster).exists():
                self.copy(MEDIA / poster, frame)
                self.loop.at(0.15, lambda: self.emit("thumb", chat=chat, id=id, path=str(frame)))
        self.loop.at(0 if f.exists() else self.loop.net(1) + min(md.get("size", 0) / 2e6, 2), done)

    # ------------------------------------------------------------ player

    def player_now(self, **extra):
        p = self.play
        self.emit("player", chat=p["chat"], id=p["id"], pos=round(p["pos"], 3), dur=p["dur"], playing=p["playing"], **extra)

    def do_play(self, c):
        m = self.get(c.get("chat"), c.get("id"))
        if not m:
            return
        if c.get("_fail"):
            self.emit("player", chat=c["chat"], id=c["id"], playing=False, error='exec: "mpv": executable file not found in $PATH')
            return
        if self.play:
            self.stopped(False)
        self.speed_now = c.get("speed") or 1.0
        self.play = {"chat": c["chat"], "id": c["id"], "pos": float(c.get("pos") or 0), "dur": float((m.get("media") or {}).get("secs") or 1), "playing": True}
        if not Path(c.get("path") or "").is_file():
            self.stopped(False)
            return
        self.player_now()
        self.tick()

    def tick(self):
        self.ticker += 1
        token = self.ticker
        def step():
            p = self.play
            if token != self.ticker or not p or not p["playing"]:
                return
            p["pos"] += 0.25 * self.speed_now
            if p["pos"] >= p["dur"]:
                self.stopped(True)
            else:
                self.player_now()
                self.loop.at(0.25, step)
        self.loop.at(0.25, step)

    def stopped(self, ended):
        p, self.play = self.play, None
        self.emit("player", chat=p["chat"], id=p["id"], pos=0, dur=p["dur"], playing=False, ended=ended)

    def do_pause(self, c):
        if self.play and self.play["playing"]:
            self.play["playing"] = False
            self.player_now()

    def do_resume(self, c):
        if self.play and not self.play["playing"]:
            self.play["playing"] = True
            self.player_now()
            self.tick()

    def do_seek(self, c):
        if self.play:
            self.play["pos"] = max(0.0, float(c.get("pos") or 0))
            self.player_now()

    def do_speed(self, c):
        self.speed_now = c.get("speed") or 1.0

    def do_stop(self, c):
        if self.play:
            self.stopped(False)

    # ------------------------------------------------------------ conta

    def do_pair_phone(self, c):
        phone = digits_of(c.get("phone"))
        if len(phone) < 8:
            self.fail("pair_phone_number", "")
        elif c.get("_fail") or self.paired:
            self.fail("pair_phone", "can't pair now")
        else:
            code = digest(self.opt.seed, phone)[:8].upper().translate(str.maketrans("01", "XY"))
            self.emit("pair_code", code=code[:4] + "-" + code[4:], phone=phone)
            self.loop.at(5, self.pair_done)

    def do_notify(self, c):
        log("notificação:", c.get("title", ""), "|", c.get("text", ""))

    def do_logout(self, c):
        if c.get("_fail"):
            self.fail("logout", "websocket not connected")
        else:
            self.logged_out()

    # ------------------------------------------------------------ roteiro

    def find(self, s):
        chat = self.jid_of(s.get("chat"))
        ref = s.get("id", "last")
        ms = self.chats.get(chat, {"msgs": []})["msgs"]
        if ref == "last":
            return next((m for m in reversed(ms) if m["sender"] != self.me and m["kind"] != "system"), None)
        if ref == "last_mine":
            return next((m for m in reversed(ms) if m["sender"] == self.me and m["kind"] != "system"), None)
        return self.get(chat, self.keys.get((chat, ref), ref))

    def incoming(self, s, new=True):
        chat = self.ensure_chat(self.jid_of(s["chat"]))
        who = s.get("from") or (chat["jid"] if chat["kind"] != "group" else next(j for j in chat["members"] if j != self.me))
        spec = {"who": who, "ago": 0, "text": s.get("text", ""), "kind": s.get("kind", "text"), **{k: v for k, v in s.items() if k in ("ref", "asset", "name", "poll", "votes", "event", "call", "of", "contacts", "loc", "invite", "link", "card", "fwd", "expires", "key", "sys", "media_kind")}}
        self.jid_person(who)
        m = self.from_spec(chat, spec, int(self.loop.now()))
        mine = m["sender"] == self.me
        m["status"] = 1
        new = new and not mine and m["kind"] not in ("system", "placeholder")
        if new:
            chat["unread"] += 1
            if chat["mute"] == 0 or chat["archived"]:
                chat["archived"] = False
        self.put(m)
        self.emit_msg(m, new=new)
        return m

    def jid_person(self, who):
        j = self.jid_of(who)
        if j not in self.people:
            self.people[j] = {"jid": j, "key": j, "name": "", "push": "", "photo": "", "about": ""}

    def typing(self, chat, who, state):
        self.emit("typing", chat=chat, jid=who, who=self.sender_name(who), state=state)

    def do(self, s):
        fn = getattr(self, "step_" + s["do"], None)
        if not fn:
            log("passo desconhecido:", s["do"])
            return
        try:
            fn(s)
        except Exception as e:
            log("passo", s, "falhou:", type(e).__name__, e)

    def step_message(self, s):
        self.incoming(s)

    def step_burst(self, s):
        for i in range(s.get("count", 10)):
            self.loop.at(i * s.get("every", 0.05), lambda i=i: self.incoming({**s, "text": "%s %d" % (s.get("text", "mensagem"), i + 1)}))

    def step_edit(self, s):
        m = self.find(s)
        m["text"], m["edited"] = s["text"], True
        self.touch(m["chat"])
        self.emit_msg(m, new=False)

    def step_delete(self, s):
        m = self.find(s)
        self.revoke(m)
        self.emit_msg(m, new=False)

    def step_removed(self, s):
        m = self.find(s)
        self.drop(m["chat"], [m["id"]])
        self.emit("removed", chat=m["chat"], ids=[m["id"]])

    def step_expire(self, s):
        m = self.find(s)
        m["expires_at"] = int(self.loop.now())
        self.expire(m)

    def step_react(self, s):
        m, who = self.find({"id": "last_mine", **s}), self.jid_of(s["from"])
        self.set_reaction(m, who, s.get("emoji", "❤️"))
        if m["sender"] == self.me and s.get("emoji", "❤️"):
            self.emit("reaction", chat=m["chat"], id=m["id"], emoji=s.get("emoji", "❤️"), who=self.sender_name(who), ts=int(self.loop.now()))
        self.emit_msg(m, new=False)

    def step_vote(self, s):
        m = self.find(s)
        m.setdefault("votes", {})[self.jid_of(s["from"])] = (s["options"], self.loop.now())
        self.emit_msg(m, new=False)

    def step_typing(self, s):
        chat = self.jid_of(s["chat"])
        who = self.jid_of(s.get("from") or chat)
        self.typing(chat, who, s.get("state", "composing"))
        if s.get("for"):
            self.loop.at(s["for"], lambda: self.typing(chat, who, "paused"))

    def step_presence(self, s):
        self.presence(self.jid_of(s["who"]), s.get("online", True), s.get("last_seen", True))

    def step_status(self, s):
        m = self.find({"id": "last_mine", **s})
        self.status(m, s["status"])

    def step_notice(self, s):
        chat = self.jid_of(s["chat"])
        t = s["type"]
        c = self.chats[chat]
        if t == "group_subject":
            c["group_name"] = s["value"]
        elif t == "group_announce":
            c["announce"], c["ro"] = bool(s["value"]), "admins" if s["value"] and self.me not in c["admins"] else ""
        elif t in ("group_add", "group_join"):
            c["members"] += [self.jid_of(p) for p in s.get("people", ()) if self.jid_of(p) not in c["members"]]
        elif t in ("group_remove", "group_leave"):
            c["members"] = [j for j in c["members"] if j not in [self.jid_of(p) for p in s.get("people", ())]]
        self.incoming({"chat": chat, "from": s.get("from", "eu"), "kind": "system", "sys": (t, s.get("value"), s.get("people", []))}, new=False) if s.get("live") else self.put(
            self.from_spec(c, {"who": s.get("from", "eu"), "ago": 0, "text": "", "kind": "system", "sys": (t, s.get("value"), s.get("people", []))}, int(self.loop.now())))
        self.emit("refresh", chat=chat)

    def step_call(self, s):
        self.incoming({**s, "kind": "call", "call": {"outcome": s.get("outcome", "missed"), **({"video": True} if s.get("video") else {}), **({"secs": s["secs"]} if s.get("secs") else {})}}, new=s.get("outcome", "missed") == "missed")

    def step_chat(self, s):
        c = self.ensure_chat(self.jid_of(s["chat"]))
        for k, v in s.get("set", {}).items():
            if k in c:
                c[k] = v
        self.touch(c["jid"])

    def step_read_elsewhere(self, s):
        c = self.chats[self.jid_of(s["chat"])]
        c.update(unread=0, marked=False)
        self.touch(c["jid"])
        self.emit("read", chat=c["jid"])

    def step_clear(self, s):
        self.forget(self.chats[self.jid_of(s["chat"])], bool(s.get("deleted")))

    def step_avatar(self, s):
        jid = self.jid_of(s["who"])
        (self.chats if jid.endswith("@g.us") else self.people)[jid]["photo"] = s.get("photo", "")
        self.do_avatar({"chat": jid}, force=True)

    def step_me(self, s):
        self.do_set_name({"text": s["name"]})

    def step_sync(self, s):
        for i, p in enumerate((5, 20, 45, 70, 90, 100)):
            self.loop.at(0.25 * (i + 1), lambda p=p: self.sync(p))

    def step_offline(self, s):
        self.connected = False
        self.state("offline")
        if s.get("for"):
            self.loop.at(s["for"], lambda: self.step_online(s))

    def step_online(self, s):
        self.connected = True
        self.state("ready", me=True)
        self.emit("offline_sync", total=s.get("missed", 0), done=False)
        for i in range(s.get("missed", 0)):
            self.incoming({"chat": s.get("chat", "rafa"), "text": "Mensagem recebida enquanto você estava sem rede (%d)" % (i + 1)})
        self.emit("offline_sync", total=s.get("missed", 0), done=True)

    def step_refused(self, s):
        self.connected = False
        self.emit("state", state="refused", why=s["why"], until=int(time.time()) + s["secs"] if s.get("secs") else 0)

    def step_replaced(self, s):
        self.connected = False
        self.state("replaced")

    def step_logged_out(self, s):
        self.logged_out()

    def step_pair(self, s):
        self.pair_done()

    def step_error(self, s):
        self.fail(s["code"], s.get("text", ""), **({"fatal": True} if s.get("fatal") else {}))
        if s.get("fatal"):
            os._exit(1)

    def step_fail(self, s):
        self.faults.add(s["cmd"], "error", s.get("times", 1), ms=s.get("ms", 0))

    def step_slow(self, s):
        self.faults.add(s["cmd"], "slow", s.get("times", 1), ms=s.get("ms", 3000))

    def step_drop(self, s):
        self.faults.add(s["cmd"], "drop", s.get("times", 1))

    def step_lose_media(self, s):
        self.find(s)["media"]["lost"] = True

    def step_emit(self, s):
        self.emit(s["event"]["t"], **{k: v for k, v in s["event"].items() if k != "t"})

    def step_exit(self, s):
        os._exit(s.get("code", 1))


def picture_size(path):
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    i = 2
    while data[:2] == b"\xff\xd8" and i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        if 0xC0 <= data[i + 1] <= 0xCF and data[i + 1] not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None


def main():
    p = arguments(__doc__)
    p.add_argument("data")
    p.add_argument("cache")
    p.add_argument("--account", default=env("WA_ACCOUNT", ""), choices=["", *wa_data.BUILD], help="senão: <data>/demo-account, ou 'work'/'trabalho' no caminho, ou personal")
    p.add_argument("--pairing", action="store_true", default=flag("PAIRING"), help="começa sem sessão")
    p.add_argument("--pair-after", type=float, default=float(env("PAIR_AFTER", "8")), help="segundos até o telefone ler o QR; -1 nunca")
    p.add_argument("--qr-codes", type=int, default=6)
    p.add_argument("--install", action="store_true", default=flag("INSTALL"), help="emite antes os eventos install do download do rustzap")
    p.add_argument("--install-fail", default=env("INSTALL_FAIL", ""), choices=["", "arch", "download", "checksum"], help="o download falha com esse erro")
    p.add_argument("--auto-reply", action="store_true", default=flag("AUTO_REPLY"))
    if len(sys.argv) < 3:
        print("usage: whatsapp.py <data dir> <cache dir>", file=sys.stderr)
        sys.exit(2)
    opt = p.parse_args()
    opt.steps = read_script(opt.script)
    loop = Loop(opt)
    b = Bridge(opt, loop)
    b.start()
    loop.run(b.handle)
    os._exit(0)


if __name__ == "__main__":
    main()
