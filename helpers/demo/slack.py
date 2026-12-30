#!/usr/bin/env python3
"""Transport falso do Slack: mesmo protocolo do helpers/slack/transport.py, com workspaces inventados."""

import copy
import hmac
import io
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "slack")]

import dexter
import slack_extra
import transport
from common import MEDIA, Faults, Loop, arguments, digest, env, flag, log, read_script, write_line

transport.APP = os.environ.get("BLOODY_CHAT_APP") or "bloody-chat-demo"
transport.emit = lambda obj: write_line(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
emit = transport.emit

TEAMS = ("T0DEMO", "T0SIDE")
ME = "U0ME"
COOKIE = "xoxd-demo-cookie"
UNACCENT = str.maketrans("áàâãäéêèëíìîïóòôõöúùûüçñ", "aaaaaeeeeiiiiooooouuuucn")
MIME = {"png": "image/png", "jpg": "image/jpeg", "gif": "image/gif", "webp": "image/webp", "mp4": "video/mp4", "ogg": "audio/ogg", "mp3": "audio/mpeg", "pdf": "application/pdf", "zip": "application/zip", "csv": "text/csv",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation"}
QUICK = {"user_customized_quick_reactions_display_feature": True, "user_customized_quick_reactions_use_frequently_used_emoji": False, "user_customized_quick_reactions_has_customized": True,
         "user_customized_quick_reactions_emoji_1": "white_check_mark", "user_customized_quick_reactions_emoji_2": "eyes", "user_customized_quick_reactions_emoji_3": "raised_hands", "preferred_skin_tone": ""}


def token_of(team):
    return "xoxc-demo-" + team


def fold(s):
    return (s or "").lower().translate(UNACCENT)


def num(ts):
    try:
        return float(ts or 0)
    except ValueError:
        return 0.0


def yes(v):
    return str(v).lower() in ("true", "1")


def load(team, now):
    raw = (HERE / "fixtures" / (team + ".json")).read_text("utf-8")
    delta = int(now) - 2000000000
    raw = re.sub(r"(?<![\d.])(19[3-9]\d{7}|200\d{7})(?!\d)", lambda m: str(int(m[0]) + delta), raw)
    raw = re.sub(r"/p(19[3-9]\d{7}|200\d{7})(?=\d{6}\b)", lambda m: "/p" + str(int(m[1]) + delta), raw)
    return json.loads(raw)


class SlackError(Exception):
    pass


class Workspace:
    def __init__(self, team, app):
        self.app, self.loop, self.id = app, app.loop, team
        now = int(self.loop.now())
        o = app.opt
        d = self.d = dexter.slack(team, now) if o.cast else load(team, now)
        if not o.cast:
            slack_extra.extend(d, now)
        slack_extra.bulk(d, now, o.bulk_chats, o.bulk_messages, o.bulk_people)
        self.users = {u["id"]: u for u in d["users"]}
        self.convs = {c["id"]: c for c in d["convs"]}
        self.dir = {c["id"]: {"is_channel": True, "is_member": False, **c} for c in d["directory"]}
        self.micro = 0
        self.last_ts = 0
        self.dnd = {"snooze_enabled": False, "dnd_enabled": team == "T0DEMO", "next_dnd_start_ts": now + 6 * 3600, "next_dnd_end_ts": now + 14 * 3600}
        self.presence = {u: "active" for u in d["active"]}
        self.prefs = {"all_notifications_prefs": json.dumps({"channels": {"C0ALERTS": {"muted": True}} if team == "T0DEMO" else {}, "global": {"global_desktop": "mentions_dms"}}), "muted_channels": "C0ALERTS" if team == "T0DEMO" else "", "sidebar_behavior": "", "channel_sections": "",
                      "enable_slackbot_view": False, "show_sidebar_avatars": True, "highlight_words": "latency", "frecency": json.dumps({"E1f44b": {"count": 9, "visits": [now * 1000 - 5000]}, "Epartyparrot": {"count": 6, "visits": [now * 1000 - 90000]}, "E1f680": {"count": 4, "visits": [now * 1000 - 200000]}}), **QUICK}
        self.uploads = {}
        for key, rs in d["replies"].items():
            conv, root = key.split("/")
            m = self.message(conv, root)
            if m:
                m.update(thread_ts=root, reply_count=len(rs), reply_users=list(dict.fromkeys(r["user"] for r in rs))[:5], reply_users_count=len({r["user"] for r in rs}), latest_reply=rs[-1]["ts"])
            for r in rs:
                r.setdefault("thread_ts", root)
                r.setdefault("parent_user_id", (m or {}).get("user", ""))
        self.subscribed = {}
        for i, key in enumerate(d["threads"]):
            rs = d["replies"].get(key, [])
            self.subscribed[key] = rs[-2]["ts"] if i == 0 and len(rs) > 1 else rs[-1]["ts"]
        if team == "T0DEMO" and not o.cast:
            for key, rs in d["replies"].items():
                if key not in self.subscribed and any(r["user"] == ME for r in rs):
                    self.subscribed[key] = rs[-1]["ts"]
            for i, m in enumerate(d["history"]["C0HISTORY"][:24]):
                r = {"user": "U0DIEGO", "ts": self.shift(m["ts"], 30), "text": "On it (%d)" % i, "thread_ts": m["ts"]}
                d["replies"]["C0HISTORY/" + m["ts"]] = [r]
                m.update(thread_ts=m["ts"], reply_count=1, reply_users=["U0DIEGO"], reply_users_count=1, latest_reply=r["ts"])
                self.subscribed["C0HISTORY/" + m["ts"]] = r["ts"]
        for conv, idx in list(d["pins"].items()):
            d["pins"][conv] = [d["history"][conv][i]["ts"] for i in idx]
            for ts in d["pins"][conv]:
                self.message(conv, ts).setdefault("pinned_to", []).append(conv)
        for c in d["convs"]:
            c.setdefault("created", now - 86400 * 200)
            c.setdefault("is_archived", False)
            if c.get("is_im") and not c.get("is_user_deleted"):
                c.setdefault("is_open", c["id"] in d["open"])
        self.read = {}
        for c in self.convs:
            k = d["counts"].get(c)
            self.read[c] = k["last_read"] if k else self.latest(c)

    # ------------------------------------------------------------ ajuda

    @staticmethod
    def shift(ts, secs):
        s, u = ts.split(".")
        return "%d.%s" % (int(s) + secs, u)

    def ts(self):
        now = int(self.loop.now())
        self.micro = self.micro + 100 if now <= self.last_ts else 1100
        self.last_ts = max(now, self.last_ts)
        return "%d.%06d" % (self.last_ts, self.micro)

    def ws(self, type, **fields):
        self.app.ws_event({"type": type, **fields, "event_ts": self.ts()})

    def latest(self, conv):
        h = self.d["history"].get(conv) or []
        return h[-1]["ts"] if h else ""

    def message(self, conv, ts):
        for m in reversed(self.d["history"].get(conv, [])):
            if m["ts"] == ts:
                return m
        for key, rs in self.d["replies"].items():
            if key.startswith(conv + "/"):
                for m in rs:
                    if m["ts"] == ts:
                        return m
        return None

    def need(self, conv, ts):
        m = self.message(conv, ts)
        if not m or m.get("subtype") == "tombstone":
            raise SlackError("message_not_found")
        return m

    def conv(self, id, member=False):
        c = self.convs.get(id) or self.dir.get(id)
        if not c:
            raise SlackError("channel_not_found")
        if member and c.get("is_channel") and not c.get("is_member"):
            raise SlackError("not_in_channel")
        return c

    def kind(self, conv):
        c = self.convs.get(conv, {})
        return "im" if c.get("is_im") else "mpim" if c.get("is_mpim") else "group" if c.get("is_private") else "channel"

    def mentions_me(self, m):
        t = m.get("text") or ""
        return any(x in t for x in ("<@%s>" % ME, "<!here>", "<!channel>", "<!everyone>"))

    def unread(self, conv):
        new = [m for m in self.d["history"].get(conv, []) if m.get("user") != ME and num(m["ts"]) > num(self.read.get(conv))]
        k = self.d["counts"].get(conv)
        dm = self.kind(conv) in ("im", "mpim")
        mentions = len(new) if dm else sum(map(self.mentions_me, new))
        if k and "mentions" in k and self.read.get(conv) == k["last_read"]:
            mentions = max(mentions, k["mentions"])
        return len(new), mentions if new else 0

    def page(self, items, p, default, key, extra=None):
        limit = max(1, min(int(p.get("limit") or default), 1000))
        at = 0
        if p.get("cursor"):
            m = re.fullmatch(r"demo:(\d+)", p["cursor"])
            if not m:
                raise SlackError("invalid_cursor")
            at = int(m[1])
        more = at + limit < len(items)
        return {key: items[at:at + limit], **(extra or {}), "response_metadata": {"next_cursor": "demo:%d" % (at + limit) if more else ""}}

    def profile_row(self, conv):
        c = self.conv(conv)
        n, mentions = self.unread(conv)
        return {**c, "last_read": self.read.get(conv, ""), "unread_count_display": n}

    def permalink(self, conv, m):
        u = "https://%s.slack.com/archives/%s/p%s" % (self.d["domain"], conv, m["ts"].replace(".", ""))
        return u + ("?thread_ts=%s&cid=%s" % (m["thread_ts"], conv) if m.get("thread_ts") and m["thread_ts"] != m["ts"] else "")

    def add(self, conv, m, quiet=False):
        thread = m.get("thread_ts")
        reply = thread and thread != m["ts"]
        if reply:
            key = conv + "/" + thread
            rs = self.d["replies"].setdefault(key, [])
            rs.append(m)
            root = self.message(conv, thread)
            if root:
                users = root.get("reply_users") or []
                if m.get("user") and m["user"] not in users:
                    users = users + [m["user"]]
                root.update(thread_ts=thread, reply_count=len(rs), reply_users=users, reply_users_count=len(users), latest_reply=m["ts"])
            if m.get("user") == ME:
                self.subscribed[key] = m["ts"]
        if not reply or m.get("subtype") == "thread_broadcast":
            self.d["history"].setdefault(conv, []).append(m)
            if m.get("user") == ME:
                self.read[conv] = m["ts"]
        if not quiet:
            self.ws("message", **{"team": self.id, **{k: v for k, v in m.items() if k != "type"}, "channel": conv, "channel_type": self.kind(conv)})
            if reply:
                root = self.message(conv, thread)
                if root:
                    self.ws("message", subtype="message_replied", hidden=True, channel=conv, message=self.view(conv, root), ts=self.ts())
                    if conv + "/" + thread in self.subscribed:
                        self.ws("update_thread_state", has_unreads=True, mention_count=0)
        return m

    def view(self, conv, m):
        key = conv + "/" + m["ts"]
        if m.get("reply_count"):
            out = {**m, "subscribed": key in self.subscribed}
            if key in self.subscribed:
                out["last_read"] = self.subscribed[key]
            return out
        return m

    def changed(self, conv, m, previous=None):
        self.ws("message", subtype="message_changed", hidden=True, channel=conv, message=self.view(conv, m), previous_message=previous or {"ts": m["ts"]}, ts=self.ts())

    def delete(self, conv, m):
        thread = m.get("thread_ts")
        old = dict(m)
        if m.get("reply_count"):
            keep = {k: m[k] for k in ("ts", "thread_ts", "reply_count", "reply_users", "reply_users_count", "latest_reply", "reactions") if k in m}
            m.clear()
            m.update(keep, subtype="tombstone", hidden=True, user="USLACKBOT", text="This message was deleted.")
            self.changed(conv, m, old)
            return
        for lst in (self.d["history"].get(conv, []), self.d["replies"].get("%s/%s" % (conv, thread), [])):
            lst[:] = [x for x in lst if x["ts"] != old["ts"]]
        if thread and thread != old["ts"]:
            root = self.message(conv, thread)
            if root:
                root["reply_count"] = max(0, root.get("reply_count", 1) - 1)
        self.ws("message", subtype="message_deleted", hidden=True, channel=conv, deleted_ts=old["ts"], previous_message=old, ts=self.ts())

    def react(self, conv, m, name, user, on):
        rs = m.setdefault("reactions", [])
        r = next((x for x in rs if x["name"] == name), None)
        if on:
            if r and user in r["users"]:
                raise SlackError("already_reacted")
            if not r:
                r = {"name": name, "users": [], "count": 0}
                rs.append(r)
            r["users"].append(user)
            r["count"] += 1
        else:
            if not r or user not in r["users"]:
                raise SlackError("no_reaction")
            r["users"].remove(user)
            r["count"] -= 1
            if r["count"] <= 0:
                rs.remove(r)
        self.ws("reaction_added" if on else "reaction_removed", user=user, reaction=name, item_user=m.get("user", ""), item={"type": "message", "channel": conv, "ts": m["ts"]})

    def unfurl(self, conv, m):
        url = re.search(r"https?://[^\s|>]+", m.get("text") or "")
        if not url or m.get("attachments"):
            return
        url = url[0].replace("&amp;", "&")
        link = re.match(r"https://%s\.slack\.com/archives/(\w+)/p(\d{10})(\d{6})" % self.d["domain"], url)
        if link:
            src = self.message(link[1], link[2] + "." + link[3])
            if not src:
                return
            u = self.users.get(src.get("user"), {"profile": {}})
            c = self.convs.get(link[1], {})
            a = {"id": 1, "is_msg_unfurl": True, "is_share": True, "channel_id": link[1], "channel_name": c.get("name", ""), "ts": src["ts"], "author_id": src.get("user", ""), "author_name": u["profile"].get("display_name", ""), "author_icon": u["profile"].get("image_72", ""),
                 "text": src.get("text", ""), "files": src.get("files", []), "message_blocks": [{"team": self.id, "channel": link[1], "ts": src["ts"], "message": {"blocks": src.get("blocks", [])}}], "from_url": url, "footer": "Posted in #" + c.get("name", "") if c.get("name") else "From a conversation"}
        else:
            host = urllib.parse.urlsplit(url).hostname or url
            a = {"id": 1, "from_url": url, "original_url": url, "service_name": host, "title": "Page at " + host, "title_link": url, "text": "Invented preview for the demo.", "fallback": host, "thumb_url": slack_extra.CDN + "trail-sunset-png.png"}
        m["attachments"] = [a]
        self.changed(conv, m)

    # ------------------------------------------------------------ sessão, equipe, pessoas

    def auth_test(self, p):
        return {"url": "https://%s.slack.com/" % self.d["domain"], "team": self.d["name"], "user": self.users[ME]["name"], "team_id": self.id, "user_id": ME, "is_enterprise_install": False}

    def team_info(self, p):
        i = self.d["icon"]
        return {"team": {"id": self.id, "name": self.d["name"], "domain": self.d["domain"], "icon": {"image_68": i, "image_88": i, "image_132": i}}}

    def client_getWebSocketURL(self, p):
        return {"primary_websocket_url": "wss://wss-primary.slack.com/", "fallback_websocket_url": "wss://wss-backup.slack.com/", "routing_context": self.id + "-demo", "ttl_seconds": 3600}

    def rtm_connect(self, p):
        return {"url": "wss://wss-primary.slack.com/link/?ticket=demo-" + self.id, "self": {"id": ME, "name": self.users[ME]["name"]}, "team": {"id": self.id, "name": self.d["name"], "domain": self.d["domain"]}}

    def users_list(self, p):
        return self.page(self.d["users"], p, 200, "members", {"cache_ts": int(self.loop.now())})

    def users_info(self, p):
        if p.get("user") not in self.users:
            raise SlackError("user_not_found")
        return {"user": self.users[p["user"]]}

    def users_getPresence(self, p):
        u = p.get("user") or ME
        out = {"presence": self.presence.get(u, "away")}
        return {**out, "online": True, "auto_away": False, "manual_away": self.presence.get(ME) != "active", "connection_count": 1} if u == ME else out

    def users_setPresence(self, p):
        self.presence[ME] = "away" if p.get("presence") == "away" else "active"
        self.ws("manual_presence_change", presence=self.presence[ME])
        return {}

    def user_changed(self, u, kind="user_change"):
        u["updated"] = int(self.loop.now())
        self.ws(kind, user=u, cache_ts=u["updated"])

    def users_profile_set(self, p):
        prof = json.loads(p.get("profile") or "{}")
        if len(prof.get("status_text", "")) > 100:
            raise SlackError("too_long")
        me = self.users[ME]
        me["profile"].update(prof)
        self.user_changed(me, "user_status_changed" if "status_text" in prof else "user_change")
        return {"username": me["name"], "profile": me["profile"]}

    def users_setPhoto(self, p):
        name = self.app.keep_image(p["_path"])
        prof = self.users[ME]["profile"]
        for k in ("image_24", "image_32", "image_48", "image_72", "image_192", "image_512", "image_1024", "image_original"):
            prof[k] = name
        self.user_changed(self.users[ME])
        return {"profile": prof}

    def users_priority_list(self, p):
        return {"users": {"vip": self.d["vips"]}}

    def users_priority_add(self, p):
        if p.get("user") not in self.d["vips"]:
            self.d["vips"].append(p.get("user"))
        return {}

    def users_priority_remove(self, p):
        self.d["vips"] = [u for u in self.d["vips"] if u != p.get("user")]
        return {}

    def users_admin_inviteBulk(self, p):
        known = {u["profile"].get("email") for u in self.d["users"]}
        return {"invites": [{"email": i["email"], "ok": False, "error": "already_in_team"} if i["email"] in known else {"email": i["email"], "ok": True} for i in json.loads(p.get("invites") or "[]")]}

    def users_admin_invite(self, p):
        if p.get("email") in {u["profile"].get("email") for u in self.d["users"]}:
            raise SlackError("already_in_team")
        return {}

    def bots_info(self, p):
        for u in self.d["users"]:
            if u["profile"].get("bot_id") == p.get("bot"):
                return {"bot": {"id": p["bot"], "name": u["profile"]["real_name"], "app_id": u["profile"]["api_app_id"], "user_id": u["id"], "deleted": False, "icons": {k: u["profile"]["image_72"] for k in ("image_36", "image_48", "image_72")}}}
        if p.get("bot") == "B0HOOK":
            return {"bot": {"id": "B0HOOK", "name": "Webhook", "app_id": "A0HOOK", "deleted": False, "icons": {"image_72": slack_extra.CDN + "robo.png"}}}
        raise SlackError("bot_not_found")

    def apps_profile_get(self, p):
        for u in self.d["users"]:
            if u["profile"].get("api_app_id") == p.get("app"):
                i = u["profile"]["image_72"]
                return {"app_profile": {"id": p["app"], "name": u["profile"]["real_name"], "desc": "Invented app that posts to the demo.", "icons": {k: i for k in ("image_36", "image_72", "image_192", "image_512", "image_1024")}, "bot_user": {"id": u["id"], "username": u["name"]}}}
        if p.get("app") in ("A0HOOK", "A0POLLS"):
            return {"app_profile": {"id": p["app"], "name": "Webhook" if p["app"] == "A0HOOK" else "Polls", "desc": "", "icons": {"image_72": slack_extra.CDN + "robo.png"}}}
        raise SlackError("app_not_found")

    # ------------------------------------------------------------ conversas

    def users_conversations(self, p):
        types = (p.get("types") or "public_channel").split(",")
        def wanted(c):
            t = "im" if c.get("is_im") else "mpim" if c.get("is_mpim") else "private_channel" if c.get("is_private") else "public_channel"
            return t in types and (c.get("is_member", True)) and not (yes(p.get("exclude_archived")) and c.get("is_archived"))
        return self.page([c for c in self.d["convs"] if wanted(c)], p, 100, "channels")

    def conversations_list(self, p):
        rows = [c for c in self.d["convs"] if c.get("is_channel") and not c.get("is_private")] + list(self.dir.values())
        return self.page([c for c in rows if not (yes(p.get("exclude_archived")) and c.get("is_archived"))], p, 100, "channels")

    def conversations_info(self, p):
        return {"channel": self.profile_row(p.get("channel"))}

    def people_of(self, conv):
        c = self.conv(conv)
        if "_members" not in self.__dict__:
            self._members = {}
        if conv not in self._members:
            if c.get("is_im"):
                self._members[conv] = list(dict.fromkeys([ME, c["user"]]))
            elif c.get("is_mpim"):
                names = c["name"].split("-", 1)[1].rsplit("-", 1)[0].split("--")
                self._members[conv] = [u["id"] for u in self.d["users"] if u["name"] in names]
            else:
                real = [u["id"] for u in self.d["users"] if not u.get("is_bot") and not u.get("deleted")]
                self._members[conv] = real if c.get("is_general") else real[:max(2, min(len(real), c.get("num_members", 8)))]
        return self._members[conv]

    def conversations_members(self, p):
        return self.page(self.people_of(p.get("channel")), p, 100, "members")

    def conversations_open(self, p):
        who = [u for u in (p.get("users") or "").split(",") if u]
        if not who or any(u not in self.users for u in who):
            raise SlackError("user_not_found")
        ids = sorted(set(who + [ME]))
        for c in self.d["convs"]:
            if (c.get("is_im") and len(who) == 1 and c["user"] == who[0]) or (c.get("is_mpim") and len(who) > 1 and sorted(self.people_of(c["id"])) == ids):
                break
        else:
            if len(who) == 1:
                c = {"id": "D9" + who[0][1:], "is_im": True, "user": who[0], "created": int(self.loop.now())}
            else:
                c = {"id": "G9" + digest(*ids)[:7].upper(), "name": "mpdm-%s-1" % "--".join(self.users[u]["name"] for u in ids), "is_mpim": True, "is_private": True, "created": int(self.loop.now())}
            self.new_conv(c)
            self.ws("im_created" if c.get("is_im") else "mpim_joined", channel=c, user=ME)
        if c["id"] not in self.d["open"]:
            self.d["open"].append(c["id"])
        self.ws("im_open" if c.get("is_im") else "mpim_open", channel=c["id"], user=ME)
        return {"channel": c, "no_op": False}

    def new_conv(self, c):
        self.d["convs"].append(c)
        self.convs[c["id"]] = c
        self.d["history"].setdefault(c["id"], [])
        self.read[c["id"]] = ""

    def conversations_close(self, p):
        self.conv(p.get("channel"))
        self.d["open"] = [c for c in self.d["open"] if c != p["channel"]]
        self.ws(self.kind(p["channel"]) + "_close", channel=p["channel"], user=ME)
        return {}

    def check_name(self, name):
        if not name or len(name) > 80 or not re.fullmatch(r"[\w-]+", name) or name != name.lower():
            raise SlackError("invalid_name_specials")
        if any(c.get("name") == name for c in [*self.convs.values(), *self.dir.values()]):
            raise SlackError("name_taken")

    def conversations_create(self, p):
        self.check_name(p.get("name"))
        private = yes(p.get("is_private"))
        c = {"id": "C9" + digest(p["name"])[:7].upper(), "name": p["name"], "is_channel": True, "is_private": private, "is_member": True, "is_archived": False, "created": int(self.loop.now()), "creator": ME, "num_members": 1, "topic": {"value": ""}, "purpose": {"value": ""}}
        self.new_conv(c)
        self._members = {**getattr(self, "_members", {}), c["id"]: [ME]}
        if not private:
            self.ws("channel_created", channel={"id": c["id"], "name": c["name"], "created": c["created"], "creator": ME})
        self.ws("group_joined" if private else "channel_joined", channel=c)
        self.system(c["id"], "channel_join", "<@%s> has joined the channel" % ME)
        return {"channel": c}

    def system(self, conv, subtype, text, **extra):
        self.add(conv, {"user": ME, "subtype": subtype, "ts": self.ts(), "text": text, **extra})

    def conversations_join(self, p):
        c = self.conv(p.get("channel"))
        if c.get("is_archived"):
            raise SlackError("is_archived")
        c = self.dir.pop(c["id"], c)
        c["is_member"] = True
        if c["id"] not in self.convs:
            self.new_conv(c)
        self.ws("channel_joined", channel=c)
        self.system(c["id"], "channel_join", "<@%s> has joined the channel" % ME)
        return {"channel": c}

    def conversations_leave(self, p):
        c = self.conv(p.get("channel"), True)
        if c.get("is_general"):
            raise SlackError("cant_leave_general")
        c["is_member"] = False
        self.ws(self.kind(c["id"]) + "_left", channel=c["id"])
        return {}

    def conversations_invite(self, p):
        c, who = self.conv(p.get("channel"), True), (p.get("users") or "").split(",")
        ps = self.people_of(c["id"])
        if all(u in ps for u in who):
            raise SlackError("already_in_channel")
        for u in who:
            if u not in self.users:
                raise SlackError("user_not_found")
            if u not in ps:
                ps.append(u)
                self.add(c["id"], {"user": u, "inviter": ME, "subtype": "channel_join", "ts": self.ts(), "text": "<@%s> has joined the channel" % u})
        c["num_members"] = len(ps)
        return {"channel": c}

    def conversations_kick(self, p):
        ps = self.people_of(p.get("channel"))
        if p.get("user") not in ps:
            raise SlackError("not_in_channel")
        if p["user"] == ME:
            raise SlackError("cant_kick_self")
        ps.remove(p["user"])
        self.add(p["channel"], {"user": p["user"], "subtype": "channel_leave", "ts": self.ts(), "text": "<@%s> has left the channel" % p["user"]})
        return {}

    def conversations_rename(self, p):
        c = self.conv(p.get("channel"), True)
        self.check_name(p.get("name"))
        old, c["name"] = c.get("name"), p["name"]
        self.ws("group_rename" if c.get("is_private") else "channel_rename", channel={**c, "name": c["name"]})
        self.system(c["id"], "channel_name", "has renamed the channel", old_name=old, name=c["name"])
        return {"channel": c}

    def set_text(self, p, what):
        c = self.conv(p.get("channel"), True)
        if len(p.get(what) or "") > 250:
            raise SlackError("too_long")
        c[what] = {"value": p.get(what) or "", "creator": ME, "last_set": int(self.loop.now())}
        self.system(c["id"], "channel_" + what, "set the channel " + what, **{what: c[what]["value"]})
        return {"channel": c, what: c[what]["value"]}

    def conversations_setTopic(self, p):
        return self.set_text(p, "topic")

    def conversations_setPurpose(self, p):
        return self.set_text(p, "purpose")

    def conversations_archive(self, p):
        c = self.conv(p.get("channel"), True)
        if c.get("is_general"):
            raise SlackError("cant_archive_general")
        if c.get("is_archived"):
            raise SlackError("already_archived")
        c["is_archived"] = True
        self.ws(self.kind(c["id"]) + "_archive", channel=c["id"], user=ME)
        return {}

    def conversations_unarchive(self, p):
        c = self.conv(p.get("channel"))
        if not c.get("is_archived"):
            raise SlackError("not_archived")
        c["is_archived"] = False
        self.ws(self.kind(c["id"]) + "_unarchive", channel=c["id"], user=ME)
        return {}

    def conversations_delete(self, p):
        c = self.conv(p.get("channel"))
        kind = self.kind(c["id"])
        self.convs.pop(c["id"], None)
        self.d["convs"] = [x for x in self.d["convs"] if x is not c]
        self.ws(kind + "_deleted", channel=c["id"])
        return {}

    def conversations_convertToPrivate(self, p):
        c = self.conv(p.get("channel"), True)
        c["is_private"] = True
        self.system(c["id"], "channel_convert_to_private", "made this channel private")
        return {}

    def admin_roles_entity_listAssignments(self, p):
        return {"role_assignments": [{"role_id": "Rl0A", "entity_id": p.get("entity_id"), "users": self.d["managers"].get(p.get("entity_id"), [])}]}

    def admin_roles_addAssignments(self, p):
        for e in (p.get("entity_ids") or p.get("entity_id") or "").split(","):
            ms = self.d["managers"].setdefault(e, [])
            ms += [u for u in (p.get("user_ids") or "").split(",") if u and u not in ms]
        return {}

    def admin_roles_removeAssignments(self, p):
        for e in (p.get("entity_ids") or p.get("entity_id") or "").split(","):
            self.d["managers"][e] = [u for u in self.d["managers"].get(e, []) if u not in (p.get("user_ids") or "").split(",")]
        return {}

    # ------------------------------------------------------------ mensagens

    def span(self, ms, p, limit):
        lo, hi, inc = p.get("oldest"), p.get("latest"), yes(p.get("inclusive"))
        if hi:
            ms = [m for m in ms if num(m["ts"]) < num(hi) or inc and m["ts"] == hi]
        if lo:
            ms = [m for m in ms if num(m["ts"]) > num(lo) or inc and m["ts"] == lo]
        return (ms[:limit] if lo and not hi else ms[-limit:]), len(ms) > limit

    def conversations_history(self, p):
        self.conv(p.get("channel"))
        got, more = self.span(self.d["history"].get(p["channel"], []), p, int(p.get("limit") or 100))
        rows = [self.view(p["channel"], m) for m in reversed(got)]
        return {"messages": rows, "has_more": more, "pin_count": len(self.d["pins"].get(p["channel"], [])), "response_metadata": {"next_cursor": ""}}

    def conversations_replies(self, p):
        self.conv(p.get("channel"))
        root = self.message(p["channel"], p.get("ts"))
        if not root:
            raise SlackError("thread_not_found")
        rs = self.d["replies"].get(p["channel"] + "/" + p["ts"], [])
        if p.get("latest") or p.get("oldest"):
            got, more = self.span(rs, p, int(p.get("limit") or 200))
            keep_root = not (p.get("latest") and p.get("latest") == p.get("oldest")) or p["latest"] == root["ts"]
            return {"messages": ([self.view(p["channel"], root)] if keep_root else []) + got, "has_more": more}
        out = self.page([self.view(p["channel"], root)] + rs, p, 200, "messages")
        out["has_more"] = bool(out["response_metadata"]["next_cursor"])
        return out

    def blocks_of(self, p):
        try:
            blocks = json.loads(p.get("blocks") or "[]")
        except ValueError:
            raise SlackError("invalid_blocks_format")
        if not isinstance(blocks, list) or len(blocks) > 50 or any(not isinstance(b, dict) or not b.get("type") for b in blocks):
            raise SlackError("invalid_blocks")
        return blocks

    def chat_postMessage(self, p):
        c = self.conv(p.get("channel"), True)
        if c.get("is_archived"):
            raise SlackError("is_archived")
        blocks, text = self.blocks_of(p), p.get("text") or ""
        if not text and not blocks:
            raise SlackError("no_text")
        if len(text) > 40000:
            raise SlackError("msg_too_long")
        m = {"type": "message", "user": ME, "ts": self.ts(), "text": text, "blocks": blocks, "team": self.id}
        if p.get("client_msg_id"):
            m["client_msg_id"] = p["client_msg_id"]
        if p.get("thread_ts"):
            m["thread_ts"] = p["thread_ts"]
            if yes(p.get("reply_broadcast")):
                m["subtype"] = "thread_broadcast"
                m["root"] = self.message(c["id"], p["thread_ts"])
        self.add(c["id"], m)
        self.loop.at(0.8, lambda: self.unfurl(c["id"], m))
        if self.app.opt.auto_reply and c.get("is_im") and c["user"] != ME:
            self.loop.at(1.5, lambda: self.ws("user_typing", channel=c["id"], user=c["user"]))
            self.loop.at(3.5, lambda: self.add(c["id"], {"user": c["user"], "ts": self.ts(), "text": "Got it :+1:"}))
        return {"channel": c["id"], "ts": m["ts"], "message": m}

    def chat_update(self, p):
        m = self.need(p.get("channel"), p.get("ts"))
        if m.get("user") != ME:
            raise SlackError("cant_update_message")
        old = dict(m)
        m.update(text=p.get("text") or "", blocks=self.blocks_of(p), edited={"user": ME, "ts": "%d.000000" % self.loop.now()})
        self.changed(p["channel"], m, old)
        return {"channel": p["channel"], "ts": m["ts"], "text": m["text"], "message": m}

    def chat_delete(self, p):
        m = self.need(p.get("channel"), p.get("ts"))
        if m.get("user") != ME and not self.users[ME].get("is_admin"):
            raise SlackError("cant_delete_message")
        self.delete(p["channel"], m)
        return {"channel": p["channel"], "ts": p["ts"]}

    def chat_deleteAttachment(self, p):
        m = self.need(p.get("channel"), p.get("ts"))
        m["attachments"] = [a for i, a in enumerate(m.get("attachments", []), 1) if str(a.get("id", i)) != str(p.get("attachment"))]
        self.changed(p["channel"], m)
        return {}

    def chat_meMessage(self, p):
        m = self.add(self.conv(p.get("channel"), True)["id"], {"user": ME, "subtype": "me_message", "ts": self.ts(), "text": p.get("text") or ""})
        return {"channel": p["channel"], "ts": m["ts"]}

    def chat_command(self, p):
        name = (p.get("command") or "").lower()
        if not any(c["name"] == name for c in self.d["commands"]):
            raise SlackError("unknown_command")
        if name == "/poll":
            self.loop.at(0.4, lambda: self.add(p["channel"], {"user": "U0SHIP", "bot_id": "B0SHIP", "ts": self.ts(), "text": "Poll: " + (p.get("text") or "?"), "blocks": [{"type": "section", "block_id": "q", "text": slack_extra.text("*Poll*\n" + (p.get("text") or "?"))}]}))
            return {}
        return {"response": "Done: %s %s" % (name, p.get("text") or "")}

    def chat_scheduleMessage(self, p):
        at = int(num(p.get("post_at")))
        if at <= self.loop.now():
            raise SlackError("time_in_past")
        if at > self.loop.now() + 120 * 86400:
            raise SlackError("time_too_far")
        self.conv(p.get("channel"), True)
        s = {"id": "Q9" + digest(self.ts())[:9].upper(), "channel_id": p["channel"], "post_at": at, "date_created": int(self.loop.now()), "text": p.get("text") or ""}
        self.d["scheduled"].append(s)
        def post():
            if s in self.d["scheduled"]:
                self.d["scheduled"].remove(s)
                self.add(p["channel"], {"user": ME, "ts": self.ts(), "text": s["text"], "blocks": self.blocks_of(p), **({"thread_ts": p["thread_ts"]} if p.get("thread_ts") else {})})
        self.loop.at(at - self.loop.now(), post, background=True)
        return {"channel": p["channel"], "scheduled_message_id": s["id"], "post_at": at, "message": {"text": s["text"]}}

    def chat_scheduledMessages_list(self, p):
        return self.page(sorted(self.d["scheduled"], key=lambda s: s["post_at"]), p, 100, "scheduled_messages")

    def chat_deleteScheduledMessage(self, p):
        n = len(self.d["scheduled"])
        self.d["scheduled"] = [s for s in self.d["scheduled"] if s["id"] != p.get("scheduled_message_id")]
        if n == len(self.d["scheduled"]):
            raise SlackError("invalid_scheduled_message_id")
        return {}

    def chat_refreshUnfurl(self, p):
        m = self.need(p.get("channel"), p.get("ts"))
        def done():
            for a in m.get("attachments", []):
                if a.get("work_object_entity"):
                    a["work_object_entity"]["layouts"]["expanded"]["updated_at"] = int(self.loop.now())
            self.changed(p["channel"], m)
        self.loop.at(0.6, done)
        return {}

    def answer_action(self, conv, ts, what, label):
        m = self.message(conv, ts)
        def done():
            if what == "open_modal":
                self.ws("view_opened", app_id="A0SHIP", view={"id": "V0DEMO", "type": "modal", "title": {"type": "plain_text", "text": "Form"}, "blocks": []})
            elif what == "only_me" or not m:
                self.ws("message", channel=conv, user="U0SHIP", bot_id="B0SHIP", is_ephemeral=True, ts=self.ts(), text="Only you can see this")
            else:
                if m.get("blocks"):
                    m["blocks"] = [b for b in m["blocks"] if b.get("block_id") != "demo_done"] + [{"type": "context", "block_id": "demo_done", "elements": [slack_extra.text("<@%s> chose *%s*" % (ME, label))]}]
                else:
                    m["attachments"] = [{**a, "footer": "Alex Morgan chose " + label} for a in m.get("attachments", [])]
                self.changed(conv, m)
        self.loop.at(0.4, done)

    def blocks_actions(self, p):
        acts, where = json.loads(p.get("actions") or "[]"), json.loads(p.get("container") or "{}")
        if not acts or not where.get("message_ts"):
            raise SlackError("invalid_arguments")
        a = acts[0]
        picked = next((v for k, v in a.items() if k.startswith("selected_") or k == "value"), a["action_id"])
        label = picked.get("value", "") if isinstance(picked, dict) else ", ".join(o.get("value", "") if isinstance(o, dict) else str(o) for o in picked) if isinstance(picked, list) else str(picked)
        self.answer_action(where.get("channel_id"), where["message_ts"], a.get("action_id"), label or a["action_id"])
        return {}

    def chat_attachmentAction(self, p):
        pay = json.loads(p.get("payload") or "{}")
        if not pay.get("actions"):
            raise SlackError("invalid_payload")
        self.answer_action(pay.get("channel_id"), pay.get("message_ts"), pay["actions"][0].get("name"), pay["actions"][0].get("value") or pay["actions"][0].get("name"))
        return {}

    def reactions_add(self, p):
        self.react(p.get("channel"), self.need(p.get("channel"), p.get("timestamp")), p.get("name"), ME, True)
        return {}

    def reactions_remove(self, p):
        self.react(p.get("channel"), self.need(p.get("channel"), p.get("timestamp")), p.get("name"), ME, False)
        return {}

    def reactions_get(self, p):
        m = self.need(p.get("channel"), p.get("timestamp"))
        return {"type": "message", "channel": p["channel"], "message": {**m, "permalink": self.permalink(p["channel"], m)}}

    def pins_list(self, p):
        rows = [(ts, self.message(p.get("channel"), ts)) for ts in self.d["pins"].get(p.get("channel"), [])]
        return {"items": [{"type": "message", "channel": p["channel"], "created": int(num(ts)) + 60, "created_by": ME, "message": {**m, "permalink": self.permalink(p["channel"], m)}} for ts, m in reversed(rows) if m]}

    def pins_add(self, p):
        conv, m = p.get("channel"), self.need(p.get("channel"), p.get("timestamp"))
        pins = self.d["pins"].setdefault(conv, [])
        if m["ts"] in pins:
            raise SlackError("already_pinned")
        pins.append(m["ts"])
        m["pinned_to"] = [*m.get("pinned_to", []), conv]
        self.ws("pin_added", user=ME, channel_id=conv, item={"type": "message", "channel": conv, "message": m})
        return {}

    def pins_remove(self, p):
        conv, m = p.get("channel"), self.need(p.get("channel"), p.get("timestamp"))
        if m["ts"] not in self.d["pins"].get(conv, []):
            raise SlackError("no_pin")
        self.d["pins"][conv].remove(m["ts"])
        m["pinned_to"] = [c for c in m.get("pinned_to", []) if c != conv]
        self.ws("pin_removed", user=ME, channel_id=conv, item={"type": "message", "channel": conv, "message": m}, has_pins=bool(self.d["pins"][conv]))
        return {}

    def conversations_mark(self, p):
        conv = self.conv(p.get("channel"), True)["id"]
        self.read[conv] = p.get("ts") or self.latest(conv)
        n, mentions = self.unread(conv)
        self.ws(self.kind(conv) + "_marked", channel=conv, ts=self.read[conv], unread_count=n, unread_count_display=n, num_mentions=mentions, num_mentions_display=mentions, mention_count=mentions, mention_count_display=mentions)
        return {}

    def subscriptions_thread_getView(self, p):
        rows = []
        for key, read in self.subscribed.items():
            conv, ts = key.split("/")
            root, rs = self.message(conv, ts), self.d["replies"].get(key, [])
            if root and rs and self.convs.get(conv, {}).get("is_member", True):
                rows.append((rs[-1]["ts"], {"root_msg": {**self.view(conv, root), "channel": conv, "last_read": read}, "latest_replies": rs[-3:], "unread_replies": [r for r in rs if num(r["ts"]) > num(read)][:20]}))
        rows.sort(key=lambda r: -num(r[0]))
        total = sum(len(r["unread_replies"]) for _, r in rows)
        if p.get("current_ts"):
            rows = [r for r in rows if num(r[0]) < num(p["current_ts"])]
        n = int(p.get("limit") or 10)
        return {"total_unread_replies": total, "new_threads_count": sum(1 for _, r in rows if r["unread_replies"]), "has_more": len(rows) > n, "threads": [r for _, r in rows[:n]]}

    def subscriptions_thread_mark(self, p):
        key = "%s/%s" % (p.get("channel"), p.get("thread_ts"))
        if key in self.subscribed:
            self.subscribed[key] = p.get("ts") or self.subscribed[key]
        self.ws("thread_marked", subscription={"type": "thread", "channel": p.get("channel"), "thread_ts": p.get("thread_ts"), "last_read": p.get("ts"), "active": True})
        return {}

    def thread_follow(self, p, on):
        key = "%s/%s" % (p.get("channel"), p.get("thread_ts"))
        root = self.need(p.get("channel"), p.get("thread_ts"))
        if on:
            self.subscribed[key] = root.get("latest_reply") or root["ts"]
        else:
            self.subscribed.pop(key, None)
        self.ws("thread_subscribed" if on else "thread_unsubscribed", subscription={"type": "thread", "channel": p["channel"], "thread_ts": p["thread_ts"], "active": on})
        return {}

    def subscriptions_thread_add(self, p):
        return self.thread_follow(p, True)

    def subscriptions_thread_remove(self, p):
        return self.thread_follow(p, False)

    # ------------------------------------------------------------ barra lateral e estado próprio

    def client_counts(self, p):
        out = {"channels": [], "ims": [], "mpims": [], "threads": {}, "activity_v2": {}}
        at_user = 0
        for id, c in self.convs.items():
            if c.get("is_channel") and not c.get("is_member"):
                continue
            n, mentions = self.unread(id)
            kind = self.kind(id)
            out["ims" if kind == "im" else "mpims" if kind == "mpim" else "channels"].append({"id": id, "last_read": self.read.get(id, ""), "latest": self.latest(id), "updated": self.latest(id), "mention_count": mentions, "has_unreads": n > 0})
            if kind in ("im", "mpim"):
                out["activity_v2"]["dm"] = out["activity_v2"].get("dm", 0) + (1 if n else 0)
            else:
                at_user += mentions
        out["activity_v2"]["at_user"] = at_user
        rs = [r for k, read in self.subscribed.items() for r in self.d["replies"].get(k, []) if r["user"] != ME and num(r["ts"]) > num(read)]
        out["threads"] = {"has_unreads": bool(rs), "mention_count": sum(map(self.mentions_me, rs)) or int(bool(rs)), "unread_count": len(rs)}
        return out

    def client_userBoot(self, p):
        now = int(self.loop.now())
        return {"self": self.users[ME], "team": {"id": self.id, "name": self.d["name"], "domain": self.d["domain"], "plan": "std" if self.id == "T0DEMO" else "", "date_create": now - 86400 * 400, "enterprise_id": "", "prefs": {"admin_customized_quick_reactions": ["white_check_mark", "eyes", "raised_hands"], "who_can_post_general": {"type": ["everyone"]}}},
                "is_open": self.d["open"], "prefs": {"show_sidebar_avatars": True, "sidebar_behavior": self.prefs["sidebar_behavior"]}}

    def sections_changed(self, kind, s=None):
        self.ws("channel_section" + kind, **({"channel_section_id": s["channel_section_id"], "name": s["name"], "channel_section_type": s["type"], "emoji": s.get("emoji", ""), "next_channel_section_id": s.get("next_channel_section_id", "")} if s else {}))

    def users_channelSections_list(self, p):
        return self.page(self.d["sections"], p, 200, "channel_sections", {"last_updated": int(self.loop.now())})

    def section(self, id):
        s = next((s for s in self.d["sections"] if s["channel_section_id"] == id), None)
        if not s:
            raise SlackError("channel_section_not_found")
        return s

    def relink(self):
        ss = self.d["sections"]
        for a, b in zip(ss, ss[1:] + [{}]):
            a["next_channel_section_id"] = b.get("channel_section_id", "")

    def users_channelSections_create(self, p):
        if not p.get("name"):
            raise SlackError("invalid_name")
        s = {"channel_section_id": "L9" + digest(p["name"], self.ts())[:8].upper(), "type": "standard", "name": p["name"], "emoji": p.get("emoji") or "", "channel_ids_page": {"channel_ids": []}}
        self.d["sections"].insert(1, s)
        self.relink()
        self.sections_changed("_upserted", s)
        return {"channel_section_id": s["channel_section_id"], "channel_section": s}

    def users_channelSections_set(self, p):
        s = self.section(p.get("channel_section_id"))
        s.update({k: p[k] for k in ("name", "emoji") if k in p})
        ss = self.d["sections"]
        ss.remove(s)
        nxt = p.get("next_channel_section_id")
        ss.insert(next((i for i, x in enumerate(ss) if x["channel_section_id"] == nxt), len(ss)), s)
        self.relink()
        self.sections_changed("_upserted", s)
        return {"channel_section": s}

    def users_channelSections_delete(self, p):
        s = self.section(p.get("channel_section_id"))
        self.d["sections"].remove(s)
        self.relink()
        self.sections_changed("_deleted", s)
        return {}

    def users_channelSections_channels_bulkUpdate(self, p):
        for r in json.loads(p.get("remove") or "[]"):
            page = self.section(r["channel_section_id"])["channel_ids_page"]
            page["channel_ids"] = [c for c in page["channel_ids"] if c not in r["channel_ids"]]
            self.sections_changed("s_channels_removed")
        for r in json.loads(p.get("insert") or "[]"):
            page = self.section(r["channel_section_id"])["channel_ids_page"]
            page["channel_ids"] = list(dict.fromkeys(r["channel_ids"] + page["channel_ids"]))
            self.sections_changed("s_channels_upserted")
        return {}

    def stars_list(self, p):
        return self.page(self.d["stars"], p, 100, "items")

    def star(self, p, on):
        ref = p.get("channel") or p.get("file")
        same = [s for s in self.d["stars"] if s.get("channel") == ref or isinstance(s.get("file"), dict) and s["file"]["id"] == ref]
        if on == bool(same):
            raise SlackError("already_starred" if on else "not_starred")
        if on:
            item = {"type": self.kind(ref), "channel": ref} if p.get("channel") else {"type": "file", "file": self.file(ref)}
            self.d["stars"].insert(0, item)
        else:
            item = same[0]
            self.d["stars"].remove(item)
        self.ws("star_added" if on else "star_removed", user=ME, item=item)
        return {}

    def stars_add(self, p):
        return self.star(p, True)

    def stars_remove(self, p):
        return self.star(p, False)

    def users_prefs_get(self, p):
        names = [n for n in (p.get("prefs") or "").split(",") if n]
        return {"prefs": {k: v for k, v in self.prefs.items() if not names or k in names}}

    def users_prefs_set(self, p):
        name, value = p.get("name"), p.get("value")
        if not name:
            raise SlackError("invalid_name")
        self.prefs[name] = value
        self.ws("pref_change", name=name, value=value)
        return {"prefs": {name: value}}

    def dnd_info(self, p):
        u = p.get("user") or ME
        return self.dnd if u == ME else self.dnd_of(u)

    def dnd_of(self, u):
        end = self.d["snoozed"].get(u)
        return {"snooze_enabled": bool(end), **({"snooze_endtime": end} if end else {}), "dnd_enabled": False, "next_dnd_start_ts": 1, "next_dnd_end_ts": 1}

    def dnd_teamInfo(self, p):
        return {"users": {u: self.dnd_of(u) for u in (p.get("users") or "").split(",") if u in self.users}}

    def dnd_changed(self):
        self.ws("dnd_updated", user=ME, dnd_status=self.dnd)

    def dnd_setSnooze(self, p):
        n = int(p.get("num_minutes") or 0)
        if n <= 0:
            raise SlackError("missing_duration")
        self.dnd.update(snooze_enabled=True, snooze_endtime=int(self.loop.now()) + n * 60, snooze_remaining=n * 60)
        self.dnd_changed()
        return dict(self.dnd)

    def dnd_endSnooze(self, p):
        if not self.dnd["snooze_enabled"]:
            raise SlackError("snooze_not_active")
        self.dnd["snooze_enabled"] = False
        self.dnd.pop("snooze_endtime", None)
        self.dnd.pop("snooze_remaining", None)
        self.dnd_changed()
        return dict(self.dnd)

    def dnd_endDnd(self, p):
        self.dnd.update(next_dnd_start_ts=self.dnd["next_dnd_start_ts"] + 86400, next_dnd_end_ts=self.dnd["next_dnd_end_ts"] + 86400)
        self.dnd_changed()
        return {}

    def emoji_list(self, p):
        return {"emoji": self.d["custom"], "cache_ts": str(int(self.loop.now()))}

    def emoji_add(self, p):
        name = p.get("name") or ""
        if not re.fullmatch(r"[a-z0-9_+'-]{1,100}", name):
            raise SlackError("error_bad_name_i18n")
        if name in self.d["custom"]:
            raise SlackError("error_name_taken")
        self.d["custom"][name] = self.app.keep_image(p["_path"])
        self.ws("emoji_changed", subtype="add", name=name, value=self.d["custom"][name])
        return {}

    def commands_list(self, p):
        return {"commands": self.d["commands"], "cache_ts": str(int(self.loop.now()))}

    def saved_list(self, p):
        return self.page(self.d["saved"], p, 50, "saved_items", {"counts": {"uncompleted_count": sum(1 for s in self.d["saved"] if s["state"] == "in_progress")}})

    def saved_add(self, p):
        self.need(p.get("item_id"), p.get("ts"))
        self.d["saved"].append({"item_type": p.get("item_type"), "item_id": p["item_id"], "ts": p["ts"], "state": "in_progress", "date_created": int(self.loop.now())})
        return {}

    def saved_delete(self, p):
        self.d["saved"] = [s for s in self.d["saved"] if (s["item_id"], s["ts"]) != (p.get("item_id"), p.get("ts"))]
        return {}

    def reminders_add(self, p):
        if not p.get("text") or not p.get("time"):
            raise SlackError("invalid_arguments")
        return {"reminder": {"id": "Rm" + digest(p["text"], p["time"])[:9].upper(), "creator": ME, "user": ME, "text": p["text"], "recurring": False, "time": int(num(p["time"])), "complete_ts": 0}}

    # ------------------------------------------------------------ busca, atividade, arquivos

    def query(self, q):
        words, rules = [], []
        for quoted, w in re.findall(r'"([^"]+)"|(\S+)', q):
            low = (quoted or w).lower()
            k, _, v = low.partition(":")
            if not quoted and v and k.lstrip("-") in ("from", "in", "has", "before", "after", "on", "is", "to", "with"):
                rules.append((k, v))
            else:
                words.append((low.rstrip("*"), low.endswith("*"), bool(quoted)))
        return words, rules

    def person_ref(self, v):
        v = v.strip("<@>")
        if v == "me":
            return ME
        return next((u["id"] for u in self.d["users"] if v.lstrip("@") in (u["id"].lower(), u["name"], u["profile"]["display_name"].lower())), "?")

    def passes(self, conv, m, rules):
        c = self.convs[conv]
        for k, v in rules:
            neg, k = k.startswith("-"), k.lstrip("-")
            day = lambda: __import__("datetime").datetime.fromtimestamp(num(m["ts"])).strftime("%Y-%m-%d")
            if k in ("from", "with", "to"):
                ok = m.get("user") == self.person_ref(v)
            elif k == "in":
                x = re.sub(r"^<?[#@]?|(\|.*)?>?$", "", v)
                ok = x in (conv.lower(), c.get("name")) or c.get("is_im") and self.person_ref(x) == c["user"]
            elif k == "has":
                ok = {"link": "http" in (m.get("text") or ""), "file": bool(m.get("files")), "pin": bool(m.get("pinned_to")), "reaction": bool(m.get("reactions"))}.get(v, any(":%s:" % r["name"] == v for r in m.get("reactions", [])))
            elif k == "is":
                ok = v != "thread" or bool(m.get("thread_ts"))
            else:
                ok = {"before": day() < v, "after": day() > v, "on": day() == v}[k]
            if bool(ok) == neg:
                return False
        return True

    def every(self):
        for conv, h in self.d["history"].items():
            if conv in self.convs:
                yield from ((conv, m) for m in h)
        for key, rs in self.d["replies"].items():
            if key.split("/")[0] in self.convs:
                yield from ((key.split("/")[0], m) for m in rs if m.get("subtype") != "thread_broadcast")

    def search_messages(self, p):
        words, rules = self.query(p.get("query") or "")
        def pattern(w, star, phrase):
            return r"(?<!\w)" + re.escape(w) + ("" if star else r"(?!\w)")
        pats = [re.compile(pattern(*w), re.I) for w in words]
        hits = [(c, m) for c, m in self.every() if m.get("text") and m.get("subtype") in (None, "bot_message", "me_message", "thread_broadcast") and all(x.search(m["text"]) for x in pats) and self.passes(c, m, rules)] if words or rules else []
        hits.sort(key=lambda h: -num(h[1]["ts"]) if p.get("sort") != "score" else -sum(len(x.findall(h[1]["text"])) for x in pats))
        def lit(t):
            if yes(p.get("highlight")) and pats:
                t = re.compile("|".join(x.pattern for x in pats), re.I).sub(lambda m: "\ue000" + m[0] + "\ue001", t)
            return t
        def row(c, m):
            v = self.convs[c]
            return {"iid": digest(c, m["ts"])[:16], "team": self.id, "type": "message", "ts": m["ts"], "user": m.get("user", ""), "username": m.get("username") or self.users.get(m.get("user"), {}).get("name", ""), "text": lit(m["text"]), "files": m.get("files", []), "attachments": m.get("attachments", []),
                    **{k: m[k] for k in ("icons", "bot_profile", "bot_id") if k in m}, "channel": {"id": c, "name": v.get("name") or v.get("user", ""), "is_im": bool(v.get("is_im")), "is_mpim": bool(v.get("is_mpim")), "is_private": bool(v.get("is_private"))}, "permalink": self.permalink(c, m)}
        n, page = int(p.get("count") or 20), int(p.get("page") or 1)
        pages = -(-len(hits) // n)
        return {"query": p.get("query"), "messages": {"total": len(hits), "paging": {"count": n, "total": len(hits), "page": page, "pages": pages}, "pagination": {"total_count": len(hits), "page": page, "per_page": n, "page_count": pages}, "matches": [row(*h) for h in hits[(page - 1) * n:page * n]]}}

    def search_inline(self, p):
        words = [fold(w) for w in (p.get("query") or "").split() if ":" not in w]
        floor = self.loop.now() - 30 * 86400
        hits = [m for c, m in self.every() if c == p.get("channel") and num(m["ts"]) > floor and words and all(any(t.startswith(w) for t in re.findall(r"\w+", fold(m.get("text")))) for w in words)]
        hits.sort(key=lambda m: -num(m["ts"]))
        n, page = int(p.get("count") or 20), int(p.get("page") or 1)
        return {"items": [{"ts": m["ts"], "channel": p["channel"], "permalink": self.permalink(p["channel"], m)} for m in hits[(page - 1) * n:page * n]], "pagination": {"total_count": len(hits), "page": page, "per_page": n, "page_count": -(-len(hits) // n)}}

    def file_page(self, rows, p, default):
        n, page = int(p.get("count") or default), int(p.get("page") or 1)
        return rows[(page - 1) * n:page * n], {"count": n, "total": len(rows), "page": page, "pages": max(1, -(-len(rows) // n))}

    def files_list(self, p):
        rows = sorted((f for f in self.d["files"] if not p.get("user") or f.get("user") == p["user"]), key=lambda f: -f.get("created", 0))
        got, paging = self.file_page(rows, p, 100)
        return {"files": got, "paging": paging}

    def search_files(self, p):
        words, rules = self.query(p.get("query") or "")
        owner = [self.person_ref(v) for k, v in rules if k == "from"]
        def hit(f):
            t = re.findall(r"\w+", fold(f.get("title") or f.get("name")))
            return f.get("title") and (not owner or f["user"] in owner) and bool(words) and all(any(x.startswith(fold(w)) if star else x == fold(w) for x in t) for w, star, _ in words)
        rows = [f for f in self.d["files"] if hit(f)]
        rows.sort(key=lambda f: -f.get("created", 0))
        got, paging = self.file_page(rows, p, 20)
        return {"files": {"total": len(rows), "paging": paging, "matches": got}}

    def file(self, id):
        f = self.d["full"].get(id) or next((f for f in self.d["files"] if f["id"] == id), None)
        if not f:
            f = next((f for h in self.d["history"].values() for m in h for f in m.get("files", []) if f["id"] == id), None)
        if not f:
            raise SlackError("file_not_found")
        return f

    def files_info(self, p):
        f = self.file(p.get("file"))
        if f["mode"] == "tombstone" if "mode" in f else False:
            raise SlackError("file_deleted")
        return {"file": f, "comments": [], "response_metadata": {"next_cursor": ""}}

    def files_getUploadURLExternal(self, p):
        if not p.get("filename"):
            raise SlackError("invalid_arguments")
        if int(p.get("length") or 0) <= 0:
            raise SlackError("missing_argument")
        if int(p["length"]) > 1 << 30:
            raise SlackError("file_upload_size_restricted")
        id = "F9" + digest(p["filename"], self.ts())[:9].upper()
        self.uploads[id] = {"name": p["filename"], "length": int(p["length"]), "snippet": p.get("snippet_type")}
        return {"upload_url": "https://files.slack.com/upload/v1/demo-%s-%s" % (self.id, id), "file_id": id}

    def new_file(self, id, title):
        u = self.uploads.pop(id)
        name = u["name"]
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else "txt"
        mime = MIME.get(ext, "text/plain" if u["snippet"] is not None else "application/octet-stream")
        f = slack_extra.file(self.id, id, name, mime, u["snippet"] or ext, u["snippet"] or ext.upper(), ME, int(self.loop.now()), u["length"], title=title or name)
        data = u.get("data", b"")
        self.d["bytes"][id] = data
        if u["snippet"] is not None:
            lines = data.decode("utf-8", "replace").split("\n")
            f.update(mode="snippet", preview="\n".join(lines[:5]), lines=len(lines), lines_more=max(0, len(lines) - 5), mimetype="text/plain")
        if mime.startswith("image/"):
            size = image_size(data)
            if size:
                w, h = size
                f.update(original_w=w, original_h=h, thumb_360=f["url_private"], thumb_360_w=min(w, 360), thumb_360_h=max(1, h * min(w, 360) // w), thumb_720=f["url_private"], thumb_720_w=min(w, 720), thumb_720_h=max(1, h * min(w, 720) // w))
        self.d["files"].append(f)
        return f

    def files_completeUploadExternal(self, p):
        files = json.loads(p.get("files") or "[]")
        if not files or any(f.get("id") not in self.uploads for f in files):
            raise SlackError("file_not_found")
        conv = self.conv(p.get("channel_id"), True)["id"]
        done = [self.new_file(f["id"], f.get("title")) for f in files]
        self.loop.at(0.6, lambda: self.add(conv, {"user": ME, "subtype": "file_share", "upload": True, "ts": self.ts(), "text": p.get("initial_comment") or "", "files": done, **({"thread_ts": p["thread_ts"]} if p.get("thread_ts") else {})}))
        return {"files": [{"id": f["id"], "title": f["title"]} for f in done]}

    def files_share(self, p):
        f, conv = self.file(p.get("file")), self.conv(p.get("channel"), True)["id"]
        self.loop.at(0.3, lambda: self.add(conv, {"user": ME, "subtype": "file_share", "upload": False, "ts": self.ts(), "text": "", "files": [f]}))
        return {"file": f}

    def activity_feed(self, p):
        want, feed = (p.get("types") or "").split(","), []
        def add(type, unread, ts, key, item):
            if type in want:
                feed.append({"is_unread": (unread and key not in self.d["activity_read"]) or ("!" + key) in self.d["activity_read"], "feed_ts": ts, "key": key, "item": {"type": type, **item}})
        for conv, c in self.convs.items():
            h = self.d["history"].get(conv, [])
            kind, read = self.kind(conv), num(self.read.get(conv))
            theirs = [m for m in h[-50:] if m.get("user") != ME]
            if kind in ("im", "mpim") and theirs:
                last, new = theirs[-1], [m for m in theirs if num(m["ts"]) > read]
                if self.users.get(last.get("user"), {}).get("is_bot"):
                    add("bot_dm_bundle", bool(new), last["ts"], "bot_dm_bundle-" + conv, {"bundle_info": {"unread_count": len(new), "payload": {"message": {"channel": conv, "ts": last["ts"]}}}})
                else:
                    add("dm", bool(new), last["ts"], "dm-" + conv, {"bundle_info": {"unread_count": len(new), "payload": {"dm_entry": {"latest_message": {"ts": self.latest(conv), "channel": conv}}}}})
            for m in h:
                ref, t = {"ts": m["ts"], "channel": conv, "author_user_id": m.get("user", "")}, m.get("text") or ""
                new = num(m["ts"]) > read
                if kind not in ("im", "mpim") and m.get("user") != ME:
                    for type, sign in (("at_user", "<@%s>" % ME), ("at_user_group", "<!subteam^S0PLATFORM"), ("at_channel", "<!channel>"), ("at_everyone", "<!everyone>"), ("at_channel", "<!here>"), ("keyword", "keyword")):
                        if sign in t:
                            add(type, new, m["ts"], "%s-%s-%s" % (type, conv, m["ts"]), {"message": ref})
                if m.get("user") == ME:
                    for r in m.get("reactions", []):
                        by = [u for u in r["users"] if u != ME]
                        if by:
                            add("message_reaction", False, m["ts"], "message_reaction-%s-%s-%s" % (conv, m["ts"], r["name"]), {"message": ref, "reaction": {"user": by[-1], "name": r["name"]}})
        for key, read in self.subscribed.items():
            conv, ts = key.split("/")
            rs = self.d["replies"].get(key, [])
            if rs:
                n = sum(1 for r in rs if num(r["ts"]) > num(read) and r["user"] != ME)
                add("thread_v2", n > 0, rs[-1]["ts"], "thread_v2-%s-%s" % (conv, ts), {"bundle_info": {"unread_count": n, "payload": {"thread_entry": {"channel_id": conv, "latest_ts": rs[-1]["ts"], "thread_ts": ts, "unread_msg_count": n}}}})
        for i, (type, conv, by) in enumerate(self.d.get("invites", [])):
            m = self.d["history"][conv][-1]
            add(type, False, self.shift(m["ts"], i), "%s-%s" % (type, conv), {"message": {"ts": m["ts"], "channel": conv, "author_user_id": by}})
        if self.id == "T0DEMO":
            m = self.d["history"]["C0GENERAL"][-1]
            add("unjoined_channel_mention", False, self.shift(m["ts"], -5), "unjoined-C0GENERAL", {"message": {"ts": m["ts"], "channel": "C0GENERAL", "author_user_id": m.get("user", "")}})
        if yes(p.get("unread_only")):
            feed = [f for f in feed if f["is_unread"]]
        feed.sort(key=lambda f: -num(f["feed_ts"]))
        return self.page(feed, p, 20, "items")

    def activity_markRead(self, p):
        self.d["activity_read"].discard("!" + str(p.get("key")))
        self.d["activity_read"].add(p.get("key"))
        return {}

    def activity_markUnread(self, p):
        for e in json.loads(p.get("entries") or "[]"):
            self.d["activity_read"].add("!" + e["key"])
        return {}

    def admin_apps_requests_list(self, p):
        scopes = [{"name": "chat:write", "description": "Send messages as Polls", "token_type": "bot"}, {"name": "commands", "description": "Add slash commands", "token_type": "bot"}, {"name": "users:read", "description": "See people in the workspace", "token_type": "user"}]
        req = {"id": "Ar0REQ1", "app": {"id": "A0POLLS", "name": "Polls", "description": "Quick polls", "icons": {"image_72": slack_extra.CDN + "robo.png"}}, "previous_resolution": None, "user": {"id": "U0LENA", "name": "lena", "email": "lena@acme.example"}, "team": {"id": self.id, "name": self.d["name"], "domain": self.d["domain"]}, "scopes": scopes, "message": "For our retros", "date_created": int(self.loop.now()) - 9000}
        return {"app_requests": [] if self.d.get("resolved") else [req], "response_metadata": {"next_cursor": ""}}

    def resolve(self, p):
        if p.get("request_id") != "Ar0REQ1":
            raise SlackError("app_request_not_found")
        self.d["resolved"] = True
        return {}

    admin_apps_approve = admin_apps_restrict = resolve

    # ------------------------------------------------------------ eventos do socket

    def sample(self, type, s):
        """Um evento plausível de qualquer tipo que o app conhece; `s` troca campos."""
        side = self.id != "T0DEMO"
        conv = s.get("channel") or ("C1GENERAL" if side else "C0GENERAL")
        user = s.get("user") or ("U0KAI" if side else "U0PRIYA")
        private = type.startswith("group_")
        dm = type.startswith("im_")
        if "channel" not in s:
            conv = {"group": "C1IDEAS" if side else "G0LEADS", "im": "D1KAI" if side else "D0DIEGO", "mpim": "C1IDEAS" if side else "G0MPIM"}.get("group" if private else "im" if dm else "mpim" if type.startswith("mpim_") else "", conv)
        c = self.convs.get(conv, {"id": conv})
        u = self.users.get(user, {"id": user})
        m = self.d["history"].get(conv, [{}])[-1]
        msg = {"type": "message", "channel": conv, "message": m, "ts": m.get("ts", "")}
        now = int(self.loop.now())
        sub = {"type": "thread", "channel": conv, "thread_ts": m.get("ts", ""), "last_read": m.get("ts", ""), "active": True}
        if type in ("reaction_added", "reaction_removed"):
            return {"user": user, "reaction": "tada", "item_user": m.get("user", ""), "item": {"type": "message", "channel": conv, "ts": m.get("ts", "")}}
        if type.endswith("_marked") and type != "thread_marked":
            return {"channel": conv, "ts": self.latest(conv), "unread_count_display": 0, "mention_count_display": 0}
        if type.startswith(("thread_", "update_thread")):
            return {"subscription": sub}
        if type.startswith("channel_section"):
            return {"channel_section_id": self.d["sections"][0]["channel_section_id"]}
        fixed = {
            "hello": {"connection_info": {"app_id": "A0DEMO"}, "region": "demo", "start": True}, "goodbye": {"source": "gateway"}, "message": {"channel": conv, "user": user, "text": "Hello from the demo", "ts": self.ts()},
            "presence_change": {"users": [user], "presence": "active"}, "manual_presence_change": {"presence": "away"}, "user_typing": {"channel": conv, "user": user}, "badge_counts_updated": {}, "dnd_updated": {"user": ME, "dnd_status": self.dnd},
            "dnd_updated_user": {"user": user, "dnd_status": {"dnd_enabled": False, "snooze_enabled": True, "snooze_endtime": now + 3600}}, "pref_change": {"name": "sidebar_behavior", "value": "hide_inactive_channels"}, "search_frecency": {"value": "updated"},
            "team_pref_change": {"name": "admin_customized_quick_reactions", "value": ["tada", "eyes", "heart"]}, "user_invalidated": {"user": {"id": user}}, "emoji_changed": {"subtype": "add", "name": "deployed"}, "pin_added": {"user": user, "channel_id": conv, "item": msg}, "pin_removed": {"user": user, "channel_id": conv, "item": msg, "has_pins": False},
            "star_added": {"user": ME, "item": {"type": self.kind(conv), "channel": conv}}, "star_removed": {"user": ME, "item": {"type": self.kind(conv), "channel": conv}}, "view_opened": {"app_id": "A0SHIP", "view": {"id": "V0DEMO", "type": "modal"}}, "dialog_opened": {"app_id": "A0SHIP", "dialog": {"title": "Form"}},
            "pong": {"reply_to": 1}, "reconnect_url": {"url": "wss://wss-primary.slack.com/reconnect"}, "desktop_notification": {"title": self.d["name"], "subtitle": "#general", "content": "Hello", "channel": conv, "msg": m.get("ts", "")}, "accounts_changed": {}, "apps_changed": {"app": {"id": "A0SHIP"}}, "bot_added": {"bot": {"id": "B0SHIP", "name": "Shipyard"}}, "bot_changed": {"bot": {"id": "B0SHIP", "name": "Shipyard"}},
        }
        if type in fixed:
            return fixed[type]
        if type in ("user_change", "user_status_changed", "user_profile_changed", "team_join"):
            return {"user": u, "cache_ts": now}
        if type.endswith(("_joined", "_created", "_rename")) and type.split("_")[0] in ("channel", "group", "im", "mpim"):
            return {"channel": c, "user": user}
        if type.startswith("file_"):
            return {"file_id": "F0DASH", "user_id": user, "file": {"id": "F0DASH"}, "channel_id": conv}
        if type.startswith("member_"):
            return {"user": user, "channel": conv, "channel_type": "C", "team": self.id}
        if type.startswith("subteam_"):
            g = next(iter(self.d["usergroups"].values()), {"id": "S0NONE"})
            return {"subteam": g, "subteam_id": g["id"]}
        if type.startswith(("sh_room", "huddle", "user_huddle")):
            return {"room": {"id": "R0DEMO", "participants": [user], "channels": [conv]}, "huddle": {"channel_id": conv}, "user": u}
        if type.startswith("draft"):
            return {"draft": {"id": "Dr0DEMO", "client_msg_id": digest("draft")[:32], "blocks": [{"type": "rich_text", "elements": [{"type": "rich_text_section", "elements": [{"type": "text", "text": "Draft from the phone"}]}]}], "destinations": [{"channel_id": conv}], "last_updated_ts": self.ts(), "is_deleted": type == "draft_delete"}}
        return {"channel": conv, "user": user}


def image_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:4] == b"GIF8":
        return int.from_bytes(data[6:8], "little"), int.from_bytes(data[8:10], "little")
    i = 2
    while data[:2] == b"\xff\xd8" and i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
        elif 0xC0 <= data[i + 1] <= 0xCF and data[i + 1] not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        else:
            i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None


def office(ext, title):
    out = io.BytesIO()
    main = {"docx": "word/document.xml", "xlsx": "xl/workbook.xml", "pptx": "ppt/presentation.xml"}.get(ext)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        def add(name, text):
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), text)
        if not main:
            add("deploy.log", "09:00 build ok\n09:03 deploy ok\n")
        else:
            add("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/></Types>')
            add(main, "<?xml version=\"1.0\"?><document>%s</document>" % title.replace("&", "&amp;").replace("<", "&lt;"))
    return out.getvalue()


class Streams:
    """Só escuta em 127.0.0.1, como o real: o player pede e o arquivo local responde."""

    def __init__(self):
        self.server, self.token, self.items = None, "", {}

    def add(self, url, data, mime):
        if not self.server:
            outer = self
            class Server(ThreadingHTTPServer):
                daemon_threads = True
                def server_bind(self):
                    self.socket.bind(self.server_address)
                    self.server_address = self.socket.getsockname()
                    self.server_name, self.server_port = self.server_address
            class Handler(BaseHTTPRequestHandler):
                protocol_version = "HTTP/1.1"
                def log_message(self, *a):
                    pass
                def do_HEAD(self):
                    self.do_GET(False)
                def do_GET(self, body=True):
                    parts = self.path.split("/")
                    item = outer.items.get(parts[2]) if len(parts) == 3 and hmac.compare_digest(parts[1], outer.token) else None
                    if not item:
                        self.send_error(404)
                        return
                    data, mime = item[1:]
                    a, b = 0, len(data) - 1
                    rng = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range") or "")
                    if rng:
                        a, b = int(rng[1]), min(int(rng[2] or b), b)
                    self.send_response(206 if rng else 200)
                    self.send_header("Content-Type", mime)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Length", str(b - a + 1))
                    if rng:
                        self.send_header("Content-Range", "bytes %d-%d/%d" % (a, b, len(data)))
                    self.end_headers()
                    if body:
                        try:
                            self.wfile.write(data[a:b + 1])
                        except OSError:
                            self.close_connection = True
            self.token = secrets.token_urlsafe(24)
            self.server = Server(("127.0.0.1", 0), Handler)
            threading.Thread(target=self.server.serve_forever, daemon=True).start()
        n = next((k for k, v in self.items.items() if v[0] == url), None) or str(len(self.items) + 1)
        self.items[n] = (url, data, mime)
        return "http://127.0.0.1:%d/%s/%s" % (self.server.server_port, self.token, n)


class Transport:
    def __init__(self, opt, loop):
        self.opt, self.loop = opt, loop
        self.creds = {"token": "", "cookie": ""}
        self.spaces = {}
        self.faults = Faults()
        self.up = False
        self.opened = 0
        self.quiet = None
        self.blocked_until = 0
        self.streams = Streams()
        self.kept = {}
        self.cancelled = set()
        self.scripted = False
        for s in opt.steps:
            if s.get("when") == "start":
                loop.at(s["at"], lambda s=s: self.do(s), scripted=s["at"])

    # ------------------------------------------------------------ workspaces

    def space(self, team):
        if team not in self.spaces:
            self.spaces[team] = Workspace(team, self)
        return self.spaces[team]

    def current(self):
        if self.opt.team:
            return self.space(self.opt.team)
        t = self.creds["token"]
        team = next((x for x in TEAMS if t == token_of(x)), None)
        if not t:
            raise SlackError("not_authed")
        if not team or not self.creds["cookie"].startswith("xoxd-"):
            raise SlackError("invalid_auth")
        return self.space(team)

    def ws_event(self, e):
        if self.up and not (self.quiet is not None and (not isinstance(e.get("type"), str) or e["type"] in self.quiet)):
            emit({"ws": "msg", "data": e})

    # ------------------------------------------------------------ comandos

    def handle(self, msg):
        op = msg.get("op")
        rid = msg.get("id")
        if op == "creds":
            self.creds = {"token": msg.get("token") or "", "cookie": msg.get("cookie") or ""}
        elif op == "ws_open":
            self.loop.at(self.loop.net(2), lambda: self.ws_open(msg))
        elif op == "ws_send":
            self.ws_send(msg.get("data") or {})
        elif op == "ws_close":
            self.ws_close("closed")
        elif op == "cancel":
            self.cancelled.add(msg.get("target"))
        elif op == "write_private":
            self.answer(rid, lambda: transport.op_write_private(msg))
        elif op in ("call", "multipart"):
            self.call(rid, msg, op)
        elif (fn := getattr(self, "op_" + str(op), None)):
            fault = self.faults.take(op)
            if fault and fault["mode"] == "drop":
                return
            wait = self.loop.net() if op in ("download", "video_frame", "post_file", "stream") else 0.005
            if fault:
                wait += fault.get("ms", 0) / 1000
                if fault["mode"] in ("error", "network"):
                    self.loop.at(wait, lambda: emit({"ok": False, "error": fault.get("error") or "http 500", "id": rid}))
                    return
            self.loop.at(wait, lambda: self.answer(rid, lambda: fn(msg)))
        else:
            emit({"id": rid, "ok": False, "error": "unknown op"})

    def answer(self, rid, fn):
        try:
            res = fn()
        except Exception as e:
            res = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
        if res is not None:
            res["id"] = rid
            emit(res)

    def call(self, rid, msg, op):
        method = msg.get("method") or ""
        fault = self.faults.take(method) or {}
        mode = fault.get("mode")
        if mode == "drop":
            return
        wait = self.loop.net() + fault.get("ms", 0) / 1000
        params = {}
        for k, v in (msg.get("params") or msg.get("fields") or {}).items():
            if v is not None:
                params[k] = json.dumps(v, separators=(",", ":")) if isinstance(v, (dict, list)) else "true" if v is True else "false" if v is False else str(v)
        if op == "multipart":
            params["_path"] = msg.get("path") or ""
        def work():
            if mode == "network":
                return {"ok": False, "error": "network: " + fault.get("error", "[Errno 110] Connection timed out"), **({} if msg.get("read") or op == "multipart" else {"uncertain": True})}
            if mode == "ratelimited":
                return {"ok": False, "error": "ratelimited"}
            if mode == "http":
                return {"ok": False, "status": fault.get("status", 502), "error": "http %d" % fault.get("status", 502)}
            if op == "multipart" and not os.path.isfile(params["_path"]):
                return {"ok": False, "error": "[Errno 2] No such file or directory: '%s'" % params["_path"]}
            body = self.respond(method, params, fault.get("error") if mode == "error" else None)
            for key, paths in (msg.get("pick") or {}).items():
                if isinstance(body.get(key), list) and paths:
                    tree = transport.pick_tree(paths)
                    body[key] = [transport.project(it, tree) for it in body[key]]
            return {"ok": True, "status": 200, "body": body}
        self.loop.at(wait, lambda: self.answer(rid, work))

    def respond(self, method, params, error=None):
        if error:
            return {"ok": False, "error": error}
        try:
            ws = self.current()
            fn = getattr(ws, method.replace(".", "_"), None) if method in METHODS else None
            if not fn:
                return {"ok": False, "error": "unknown_method", "req_method": method}
            return copy.deepcopy({"ok": True, **fn(params)})
        except SlackError as e:
            return {"ok": False, "error": str(e)}
        except (KeyError, ValueError, TypeError, StopIteration) as e:
            log(method, type(e).__name__, e)
            return {"ok": False, "error": "invalid_arguments", "response_metadata": {"messages": [str(e)]}}

    # ------------------------------------------------------------ socket

    def ws_open(self, msg):
        u = urllib.parse.urlsplit(msg.get("url") or "")
        if u.scheme != "wss" or not transport.is_slack(u.hostname):
            emit({"ws": "closed", "reason": "connect: not a slack.com socket"})
            return
        if self.loop.elapsed() < self.blocked_until:
            emit({"ws": "closed", "reason": "connect: [Errno 101] Network is unreachable"})
            return
        try:
            ws = self.current()
        except SlackError:
            emit({"ws": "closed", "reason": "connect: handshake: HTTP/1.1 401 Unauthorized"})
            return
        if self.up:
            self.ws_close("closed")
        self.quiet = set(msg["quiet"]) if isinstance(msg.get("quiet"), list) else None
        self.up = True
        self.opened += 1
        n = self.opened
        emit({"ws": "open"})
        ws.ws("hello", **ws.sample("hello", {}))
        if not self.scripted:
            self.scripted = True
            for s in self.opt.steps:
                if s.get("when") != "start" and s.get("team", ws.id) == ws.id:
                    self.loop.at(s["at"], lambda s=s: self.do(s), scripted=s["at"])

    def ws_close(self, reason):
        if self.up:
            self.up = False
            emit({"ws": "closed", "reason": reason})

    def ws_send(self, data):
        if not self.up:
            return
        ws, t = self.current(), data.get("type")
        if t == "ping":
            self.ws_event({"type": "pong", "reply_to": data.get("id")})
        elif t == "presence_sub":
            for state in ("active", "away"):
                who = [u for u in data.get("ids") or [] if ws.presence.get(u, "away") == state]
                if who:
                    ws.ws("presence_change", users=who, presence=state)
        elif t in ("typing", "tickle"):
            self.ws_event({"ok": True, "reply_to": data.get("id"), "ts": ws.ts()})

    # ------------------------------------------------------------ arquivos

    def fetch(self, url):
        """O conteúdo local que faz as vezes de uma URL: (bytes, mime) ou None (404)."""
        u = urllib.parse.urlsplit(url)
        path = urllib.parse.unquote(u.path)
        name = path.rsplit("/", 1)[-1]
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if url in self.kept:
            return self.kept[url]
        if "/bloody-demo/" in path:
            p = MEDIA / ("dexter" if "/dexter/" in path else "slack") / name
            return (p.read_bytes(), MIME.get(ext, "image/png")) if p.exists() else None
        if "production-standard-emoji-assets" in path:
            return self.emoji(name[:-4])
        m = re.match(r"/files-(pri|tmb)/(T\w+)-(F\w+)/", path)
        if m:
            if m[2] not in TEAMS:
                return None
            d = self.space(m[2]).d
            asset = d["assets"].get("%s:%s" % (m[3], name)) or d["assets"].get(m[3])
            if m[3] in d["bytes"]:
                b = d["bytes"][m[3]]
                f = next((f for f in d["files"] if f["id"] == m[3]), {})
                return b if isinstance(b, tuple) else (b.encode() if isinstance(b, str) else b, f.get("mimetype") or "text/plain")
            if asset:
                p = MEDIA / asset
                return p.read_bytes(), MIME.get(p.suffix[1:], "application/octet-stream")
        if ext in ("docx", "xlsx", "pptx", "zip"):
            return office(ext, name), MIME[ext]
        if ext == "pdf":
            return (MEDIA / "roteiro.pdf").read_bytes(), MIME["pdf"]
        if ext in ("png", "jpg", "jpeg", "gif", "webp"):
            pick = sorted(p.name for p in MEDIA.glob("*.jpg") if p.name.count(".") == 1 and p.name[1] != "_")
            return (MEDIA / pick[int(digest(url)[:6], 16) % len(pick)]).read_bytes(), "image/jpeg"
        if ext == "ts":
            return b"const ttl = config.session.ttl * 1000\n", "text/plain"
        return (b"<!doctype html><title>Demo</title>", "text/html") if m or not ext else None

    @staticmethod
    def emoji(hexes):
        try:
            glyph = "".join(chr(int(h, 16)) for h in hexes.split("-"))
            r = subprocess.run(["magick", "-background", "none", "pango:<span font=\"Noto Color Emoji 96\">%s</span>" % glyph, "-trim", "+repage", "-resize", "128x128", "-gravity", "center", "-extent", "128x128", "-strip", "png:-"], capture_output=True, timeout=10)
            return (r.stdout, "image/png") if r.returncode == 0 and r.stdout else None
        except (ValueError, OSError, subprocess.TimeoutExpired):
            return None

    def keep_image(self, path):
        data = Path(path).read_bytes()
        ext = Path(path).suffix.lstrip(".").lower() or "png"
        url = "https://ca.slack-edge.com/bloody-kept/%s.%s" % (digest(data.hex())[:16], ext)
        self.kept[url] = (data, MIME.get(ext, "image/png"))
        return url

    def op_download(self, msg):
        url, dest = msg["url"], msg["dest"]
        transport.download_host(url, bool(msg.get("slack_images_only")))
        if msg.get("reuse"):
            try:
                if os.path.getsize(dest) > 0:
                    os.utime(dest)
                    transport.hold(dest)
                    return {"ok": True, "path": dest, "mime": "", "cached": True}
            except OSError:
                pass
        got = self.fetch(url)
        if not got:
            return {"ok": False, "error": "http 404"}
        data, mime = got
        if mime.startswith("text/html") and not msg.get("html_ok"):
            return {"ok": False, "error": "html"}
        def finish():
            path = dest
            os.makedirs(os.path.dirname(path), exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix=".bloody-chat-", suffix=".part", dir=os.path.dirname(path))
            with os.fdopen(fd, "wb") as f:
                f.write(data)
            if msg.get("no_clobber"):
                path = transport.free_name(path)
            os.replace(tmp, path)
            if not msg.get("no_clobber"):
                transport.hold(path)
            return {"ok": True, "path": path, "mime": mime}
        if not msg.get("progress"):
            return finish()
        steps, pace = max(1, min(12, len(data) // 16000)), self.pace()
        rid = msg.get("id")
        def step(i):
            if rid in self.cancelled:
                self.cancelled.discard(rid)
                emit({"ok": False, "error": "cancelled", "cancelled": True, "id": rid})
                return
            if i > steps:
                self.answer(rid, finish)
                return
            emit({"id": rid, "progress": len(data) * i // steps, "total": len(data)})
            self.loop.at(pace if i < steps else 0.01, lambda: step(i + 1))
        self.loop.at(pace, lambda: step(1))
        return None

    def op_video_frame(self, msg):
        dest = msg["dest"]
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            os.utime(dest)
            transport.hold(dest)
            return {"ok": True, "path": dest, "cached": True}
        got = self.fetch(msg["url"])
        if not got or got[1] != "video/mp4":
            return {"ok": False, "error": "no frame"}
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with tempfile.NamedTemporaryFile(suffix=".mp4") as f:
            f.write(got[0])
            f.flush()
            try:
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(msg.get("at", 1.0)), "-i", f.name, "-frames:v", "1", "-vf", "scale=640:-2,gblur=sigma=%s" % msg.get("blur", 6), "-q:v", "4", dest], capture_output=True, timeout=40, check=True)
            except FileNotFoundError:
                return {"ok": False, "error": "no ffmpeg"}
            except subprocess.SubprocessError:
                return {"ok": False, "error": "no frame"}
        transport.hold(dest)
        return {"ok": True, "path": dest}

    def op_stream(self, msg):
        got = self.fetch(msg["url"]) or (b"", "application/octet-stream")
        return {"ok": True, "url": self.streams.add(msg["url"], *got)}

    @staticmethod
    def pace():
        return float(env("PACE", "0.12"))

    def op_post_file(self, msg):
        rid = msg.get("id")
        data = str(msg["data"]).encode() if msg.get("data") is not None else Path(msg.get("path") or "").read_bytes()
        m = re.fullmatch(r"https://files\.slack\.com/upload/v1/demo-(T\w+?)-(F\w+)", msg.get("url") or "")
        up = self.space(m[1]).uploads.get(m[2]) if m and m[1] in TEAMS else None
        if not up:
            return {"ok": False, "status": 404, "text": "not found"}
        steps = max(2, min(20, len(data) // 60000))
        def step(i):
            if rid in self.cancelled:
                self.cancelled.discard(rid)
                emit({"ok": False, "error": "cancelled", "cancelled": True, "id": rid})
                return
            if msg.get("progress"):
                emit({"id": rid, "progress": len(data) * i // steps, "total": len(data)})
            if i < steps:
                self.loop.at(self.pace(), lambda: step(i + 1))
            else:
                up["data"] = data
                emit({"ok": True, "status": 200, "text": "OK - %d" % len(data), "id": rid})
        self.loop.at(0.05, lambda: step(1))
        return None

    # ------------------------------------------------------------ login, chaveiro, arquivos privados

    def op_login_challenge(self, msg):
        return {"ok": True, "challenge": digest(self.opt.seed, self.loop.rnd.random()) if self.loop.fixed else secrets.token_hex(32)}

    op_read_cookie = staticmethod(lambda msg: transport.op_read_cookie(msg))
    op_sweep = staticmethod(lambda msg: transport.op_sweep(msg))

    @staticmethod
    def keyring_file():
        return Path(transport.run_dir() or transport.xdg_dir("XDG_DATA_HOME", ".local/share")) / "demo-keyring.json"

    def keyring(self):
        f = self.keyring_file()
        if f.exists():
            return json.loads(f.read_text())
        return {} if self.opt.signed_out else {t: json.dumps({"token": token_of(t), "cookie": COOKIE}) for t in TEAMS}

    def save_keyring(self, ring):
        f = self.keyring_file()
        f.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        f.touch(mode=0o600)
        f.write_text(json.dumps(ring))

    @staticmethod
    def team_of(msg):
        t = msg.get("team") or ""
        if not t or not t.isascii() or not t.isalnum():
            raise ValueError("bad team")
        return t

    def op_secret_store(self, msg):
        team = self.team_of(msg)
        self.save_keyring({**self.keyring(), team: msg.get("secret") or ""})
        return {"ok": True}

    def op_secret_lookup(self, msg):
        s = self.keyring().get(self.team_of(msg))
        return {"ok": True, "secret": s} if s else {"ok": False, "error": "not in the keyring"}

    def op_secret_clear(self, msg):
        ring, team = self.keyring(), self.team_of(msg)
        had = ring.pop(team, None) is not None
        self.save_keyring(ring)
        return {"ok": had}

    # ------------------------------------------------------------ roteiro

    def do(self, s):
        fn = getattr(self, "step_" + s["do"], None)
        if not fn:
            log("passo desconhecido:", s["do"])
            return
        try:
            fn(s)
        except Exception as e:
            log("passo", s, "falhou:", type(e).__name__, e)

    def who(self, ws, ref):
        return ref if ref in ws.users else ws.person_ref(str(ref).lower())

    def where(self, ws, ref):
        return ref if ref in ws.convs else next(c["id"] for c in ws.convs.values() if c.get("name") == str(ref).lstrip("#"))

    def target(self, s, mine=False):
        ws = self.current()
        conv = self.where(ws, s["channel"])
        ref = s.get("ts", "last_mine" if mine else "last")
        ms = ws.d["replies"].get(conv + "/" + s["thread_ts"], []) if s.get("thread_ts") else ws.d["history"].get(conv, [])
        if ref in ("last", "last_mine"):
            return ws, conv, next(m for m in reversed(ms) if (m.get("user") == ME) == (ref == "last_mine") and m.get("subtype") in (None, "file_share", "thread_broadcast"))
        return ws, conv, ws.need(conv, ref)

    def step_message(self, s):
        ws = self.current()
        conv = self.where(ws, s["channel"])
        c = ws.convs[conv]
        user = self.who(ws, s["user"]) if s.get("user") else c.get("user") or next(u for u in ws.people_of(conv) if u != ME)
        m = {"user": user, "ts": ws.ts(), "text": s.get("text", ""), **{k: s[k] for k in ("blocks", "attachments", "files", "subtype", "username", "icons", "bot_id") if k in s}}
        if s.get("thread"):
            last = [x for x in ws.d["history"][conv] if x.get("reply_count")] or ws.d["history"][conv]
            m["thread_ts"] = last[-1]["ts"] if s["thread"] == "last" else s["thread"]
            if s.get("broadcast"):
                m["subtype"] = "thread_broadcast"
        if s.get("ephemeral"):
            ws.ws("message", channel=conv, is_ephemeral=True, **m)
        else:
            ws.add(conv, m)

    def step_burst(self, s):
        for i in range(s.get("count", 10)):
            self.loop.at(i * s.get("every", 0.05), lambda i=i: self.step_message({**s, "text": "%s %d" % (s.get("text", "message"), i + 1)}))

    def step_edit(self, s):
        ws, conv, m = self.target(s)
        old = dict(m)
        m.update(text=s["text"], blocks=s.get("blocks", []), edited={"user": m.get("user", ""), "ts": "%d.000000" % self.loop.now()})
        ws.changed(conv, m, old)

    def step_delete(self, s):
        ws, conv, m = self.target(s)
        ws.delete(conv, m)

    def step_react(self, s):
        ws, conv, m = self.target(s, mine=True)
        ws.react(conv, m, s.get("name", "tada"), self.who(ws, s["user"]), not s.get("remove"))

    def step_typing(self, s):
        ws = self.current()
        conv = self.where(ws, s["channel"])
        ws.ws("user_typing", channel=conv, user=self.who(ws, s["user"]), **({"thread_ts": s["thread_ts"]} if s.get("thread_ts") else {}))

    def step_presence(self, s):
        ws = self.current()
        u = self.who(ws, s["user"])
        ws.presence[u] = s.get("presence", "active")
        ws.ws("presence_change", users=[u], presence=ws.presence[u])

    def step_status(self, s):
        ws = self.current()
        u = ws.users[self.who(ws, s["user"])]
        u["profile"].update(status_text=s.get("text", ""), status_emoji=s.get("emoji", ""), status_expiration=s.get("expiration", 0))
        ws.user_changed(u, "user_status_changed")

    def step_dnd(self, s):
        ws = self.current()
        u = self.who(ws, s["user"])
        ws.d["snoozed"][u] = int(self.loop.now()) + 60 * s.get("minutes", 60)
        ws.ws("dnd_updated_user", user=u, dnd_status=ws.dnd_of(u))

    def step_read_elsewhere(self, s):
        self.current().conversations_mark({"channel": self.where(self.current(), s["channel"])})

    def step_disconnect(self, s):
        self.blocked_until = self.loop.elapsed() + s.get("for", 0)
        self.ws_close(s.get("reason", "closed"))

    def step_goodbye(self, s):
        self.current().ws("goodbye", source="gateway")

    def step_event(self, s):
        ws = self.current()
        ws.ws(s["type"], **{**ws.sample(s["type"], s), **{k: v for k, v in s.items() if k not in ("at", "do", "type", "team", "when")}})

    def step_emit(self, s):
        emit(s["event"])

    def step_expire(self, s):
        self.faults.add("*", "error", -1, error=s.get("error", "token_revoked"))
        self.ws_close("server closed")

    def step_fail(self, s):
        self.faults.add(s.get("method") or s["op"], s.get("mode", "error"), s.get("times", 1), **{k: v for k, v in {"error": s.get("error") if s.get("error") or s.get("mode", "error") != "error" else "internal_error", "status": s.get("status"), "ms": s.get("ms", 0)}.items() if v is not None})

    def step_slow(self, s):
        self.faults.add(s.get("method") or s["op"], "slow", s.get("times", 1), ms=s.get("ms", 3000))

    def step_drop(self, s):
        self.faults.add(s.get("method") or s["op"], "drop", s.get("times", 1))

    def step_exit(self, s):
        os._exit(s.get("code", 1))


METHODS = frozenset(("auth.test team.info users.list users.info users.getPresence users.setPresence users.profile.set users.setPhoto users.priority.list users.priority.add users.priority.remove users.admin.inviteBulk users.admin.invite bots.info apps.profile.get users.conversations "
                             "conversations.list conversations.info conversations.members conversations.open conversations.close conversations.create conversations.join conversations.leave conversations.invite conversations.kick conversations.rename conversations.setTopic conversations.setPurpose conversations.archive "
                             "conversations.unarchive conversations.delete conversations.convertToPrivate admin.roles.entity.listAssignments admin.roles.addAssignments admin.roles.removeAssignments conversations.history conversations.replies chat.postMessage chat.update chat.delete chat.deleteAttachment chat.meMessage chat.command "
                             "chat.scheduleMessage chat.scheduledMessages.list chat.deleteScheduledMessage chat.refreshUnfurl chat.attachmentAction blocks.actions reactions.add reactions.remove reactions.get pins.list pins.add pins.remove conversations.mark subscriptions.thread.getView subscriptions.thread.mark "
                             "subscriptions.thread.add subscriptions.thread.remove client.counts client.userBoot users.channelSections.list users.channelSections.create users.channelSections.set users.channelSections.delete users.channelSections.channels.bulkUpdate stars.list stars.add stars.remove users.prefs.get "
                             "users.prefs.set dnd.info dnd.teamInfo dnd.setSnooze dnd.endSnooze dnd.endDnd emoji.list emoji.add commands.list saved.list saved.add saved.delete reminders.add search.messages search.inline search.files activity.feed activity.markRead activity.markUnread files.list files.info "
                             "files.getUploadURLExternal files.completeUploadExternal files.share admin.apps.requests.list admin.apps.approve admin.apps.restrict client.getWebSocketURL rtm.connect").split())


def printed(what):
    names = {"T0DEMO": ("acme", "Acme"), "T0SIDE": ("sideprojects", "Side Projects")}
    if what == "accounts":
        return {"accounts": [{"teamId": t, "domain": d, "name": n, "userId": ME, "icon": "https://ca.slack-edge.com/bloody-demo/icone-%s.png" % n.lower().replace(" ", "-"), "vault": "keyring"} for t, (d, n) in names.items()]}
    return {"active": "T0DEMO", "teams": {"T0DEMO": {"lastConv": "C0ENG", "collapsed": ["L0APPS"], "sentLog": [], "emojiFrecency": {"tada": {"count": 3, "visits": []}},
                                                     "drafts": {"C0DESIGN": "The *darker* hero works best with <@U0NOAH>'s type :art:", "D0SAM": "I can talk in ten minutes", "C0RANDOM": "- first\n- second"}}, "T0SIDE": {"lastConv": "C1IDEAS", "collapsed": [], "drafts": {}, "sentLog": [], "emojiFrecency": {}}}}


def main():
    p = arguments(__doc__)
    p.add_argument("--team", default=env("SLACK_TEAM", ""), choices=["", *TEAMS], help="workspace fixo; senão o token decide")
    p.add_argument("--signed-out", action="store_true", default=flag("SIGNED_OUT"), help="chaveiro vazio no começo")
    p.add_argument("--auto-reply", action="store_true", default=flag("AUTO_REPLY"))
    p.add_argument("--print", choices=["accounts", "settings"], help="mostra o accounts.json ou o settings.json (com rascunhos) do demo e sai")
    opt = p.parse_args()
    if opt.print:
        print(json.dumps(printed(opt.print), ensure_ascii=False, indent=2))
        return
    opt.steps = read_script(opt.script)
    loop = Loop(opt)
    t = Transport(opt, loop)
    loop.run(t.handle)
    t.ws_close("closed")
    os._exit(0)


if __name__ == "__main__":
    main()
