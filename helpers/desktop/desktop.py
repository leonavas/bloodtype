#!/usr/bin/env python3
"""What the app needs from the desktop, in a process of its own: notifications, the place of the
window on Hyprland and the search for updates. JSON lines on the standard streams; it ends with them.

It has no credentials. The only address it opens is the one in the setting `update_source`."""
import heapq
import json
import os
import re
import selectors
import subprocess
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus import Bus, Variant  # noqa: E402
from hypr import Hyprland, Window  # noqa: E402

NOTIFY = ("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications")
LINE = 1 << 20
LOG = os.environ.get("BLOODY_DESKTOP_LOG", "")


class App:
    def __init__(self):
        self.pick, self.timers, self.turn = selectors.DefaultSelector(), [], 0
        self.lock = threading.Lock()
        self.hypr = Hyprland()
        self.window = Window(self.hypr, self.send, self.later)
        self.bus, self.caps, self.ids, self.keys = None, [], {}, {}
        self.name, self.base, self.watching = "Bloodtype", "", False
        self.children = []

    def note(self, way, line):
        """For tests: BLOODY_DESKTOP_LOG names a file with everything that is said here."""
        if LOG:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write("%.3f %s %s\n" % (time.monotonic(), way, line))

    def send(self, **o):
        with self.lock:
            self.note("<", json.dumps(o, ensure_ascii=False))
            sys.stdout.write(json.dumps(o, ensure_ascii=False) + "\n")
            sys.stdout.flush()

    def later(self, ms, f):
        cell = [f]
        self.turn += 1
        heapq.heappush(self.timers, (time.monotonic() + ms / 1000, self.turn, cell))
        return lambda: cell.__setitem__(0, None)

    # ---- notifications
    def connect(self):
        if self.bus:
            return True
        try:
            self.bus = Bus()
            self.bus.listen(NOTIFY[2])
            self.bus.call(*NOTIFY, "GetCapabilities", then=self.capable)
            self.pick.register(self.bus, selectors.EVENT_READ, self.hear_bus)
        except (OSError, ValueError) as e:
            self.bus = None
            print("desktop: no session bus:", e, file=sys.stderr)
        return self.bus is not None

    def capable(self, ok, args):
        self.caps = args[0] if ok and args else []
        self.send(e="caps", notify=self.caps, hyprland=self.hypr.on)

    def notify(self, o):
        if not self.connect():
            return
        key = o["key"]
        hints = {"desktop-entry": Variant("s", "bloodtype"), "category": Variant("s", "im.received"), "suppress-sound": Variant("b", True)}
        if o.get("image"):
            hints["image-path"] = Variant("s", o["image"])
        if o.get("argv"):
            hints["omarchy-exec-argv"] = Variant("s", json.dumps(o["argv"]))
        if o.get("sticky"):
            hints["omarchy-sticky"] = Variant("b", True)
        acts = ["default", o.get("open", "Open")]
        if o.get("reply") and "inline-reply" in self.caps:
            acts += ["inline-reply", o["reply"]]
            hints["x-kde-reply-placeholder-text"] = Variant("s", o["reply"])

        def done(ok, args):
            if ok and args:
                self.ids[args[0]] = key
                self.keys[key] = args[0]
                while len(self.ids) > 200:
                    gone = next(iter(self.ids))
                    self.keys.pop(self.ids.pop(gone), None)
        try:
            self.bus.call(*NOTIFY, "Notify", "susssasa{sv}i",
                          [self.name, self.keys.get(key, 0), o.get("icon", ""), o["title"], o.get("body", ""), acts, hints, -1], done)
        except OSError:
            self.lose_bus()

    def dismiss(self, prefix):
        for key in [k for k in self.keys if k.startswith(prefix)]:
            n = self.keys.pop(key)
            self.ids.pop(n, None)
            try:
                self.bus.call(*NOTIFY, "CloseNotification", "u", [n])
            except OSError:
                return self.lose_bus()

    def lose_bus(self):
        if self.bus:
            try:
                self.pick.unregister(self.bus)
            except (KeyError, ValueError):
                pass
            self.bus.s.close()
        self.bus = None

    def hear_bus(self):
        try:
            got = self.bus.ready()
        except (OSError, ValueError, IndexError, KeyError):
            return self.lose_bus()
        for iface, member, args in got:
            if iface != NOTIFY[2] or not args or args[0] not in self.ids:
                continue
            key = self.ids[args[0]]
            if member == "ActionInvoked" and args[1] == "default":
                self.send(e="clicked", key=key)
            elif member == "NotificationReplied":
                self.send(e="reply", key=key, text=args[1])
            elif member == "NotificationClosed":
                self.ids.pop(args[0], None)
                self.keys.pop(key, None)

    # ---- updates
    def check(self, o):
        def run():
            try:
                with open_source(o["source"]) as r:
                    raw = r.read(65537)
                if len(raw) > 65536:
                    raise ValueError("the answer is too long")
                body = raw.decode("utf-8", "replace").strip()
                version = str(json.loads(body).get("version", "")) if body.startswith("{") else body
                if not re.fullmatch(r"v?\d+(\.\d+){0,3}([-+][0-9A-Za-z.-]{1,20})?", version):
                    raise ValueError("no version at that address")
                self.send(e="checked", version=version.lstrip("v"), hand=o.get("hand", False), why="")
            except Exception as e:
                self.send(e="checked", version="", hand=o.get("hand", False), why=str(getattr(e, "reason", e))[:160])
        threading.Thread(target=run, daemon=True).start()

    def update(self, argv):
        try:
            self.children.append(subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True))
        except OSError:
            self.send(e="update-failed")

    def outcome(self, wait):
        """The updater writes `<base>.json` when it starts and `<base>.rc` when it ends."""
        def read(end, most):
            try:
                with open(self.base + end, encoding="utf-8", errors="replace") as f:
                    return f.read(most)
            except OSError:
                return None
        note, code = read(".json", 4096), read(".rc", 16)
        if note is None or code is None:
            self.watching = wait
            if wait:
                self.later(1000, lambda: self.outcome(True))
            return
        self.watching = False
        lines = [x.strip() for x in (read(".log", 65536) or "").split("\n") if x.strip()]
        for end in (".json", ".rc", ".log"):
            try:
                os.unlink(self.base + end)
            except OSError:
                pass
        try:
            n = json.loads(note)
            bad = [x for x in lines if re.match(r"(error|fatal|install):", x)]
            why = re.sub(r"^(error|fatal|install):\s*", "", (bad or lines or [""])[0 if bad else -1])[:160]
            self.send(e="updated", code=int(code), to=str(n.get("to", "")), open=n.get("open") is True, log=why, **{"from": str(n.get("from", ""))})
        except (ValueError, AttributeError):
            self.send(e="update-failed")

    # ---- the loop
    def hear_app(self):
        got = os.read(0, 65536)
        if not got:
            raise SystemExit(0)
        self.buf = getattr(self, "buf", b"") + got
        *lines, self.buf = self.buf.split(b"\n")
        if len(self.buf) > LINE:
            raise SystemExit("desktop: a line is too long")
        for raw in lines:
            self.note(">", raw.decode("utf-8", "replace"))
            try:
                self.run_one(json.loads(raw))
            except (ValueError, KeyError, TypeError) as e:
                print("desktop: bad request:", repr(e)[:200], file=sys.stderr)

    def run_one(self, o):
        c = o["c"]
        if c == "hello":
            self.base, self.window.cls = o["base"], o["app"]
            data = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
            # An icon tag wins over the desktop entry, and the entry's icon follows the theme.
            self.window.icon = "" if os.path.exists(f"{data}/applications/{o['app']}.desktop") else o["icon"]
            self.connect()
            self.send(e="caps", notify=self.caps, hyprland=self.hypr.on)
        elif c == "options":
            self.window.o.update({k: o[k] for k in ("special", "in_special", "hide", "foreground") if k in o})
        elif c == "window":
            self.window.do(o["op"], o["mapped"], o["focused"])
        elif c == "notify":
            self.notify(o)
        elif c == "dismiss":
            self.dismiss(o["key"])
        elif c == "check":
            self.check(o)
        elif c == "update":
            self.update(o["argv"])
        elif c == "outcome" and not self.watching:
            self.outcome(o["wait"])

    def hear_hypr(self):
        try:
            for name, data in self.hypr.read():
                self.window.heard(name, data)
        except OSError:
            self.pick.unregister(self.hypr.events)
            self.hypr.on = False

    def loop(self):
        self.pick.register(0, selectors.EVENT_READ, self.hear_app)
        if self.hypr.events:
            self.pick.register(self.hypr.events, selectors.EVENT_READ, self.hear_hypr)
        while True:
            wait = max(self.timers[0][0] - time.monotonic(), 0) if self.timers else None
            for key, _ in self.pick.select(wait):
                key.data()
            while self.timers and self.timers[0][0] <= time.monotonic():
                f = heapq.heappop(self.timers)[2][0]
                if f:
                    f()
            self.children = [p for p in self.children if p.poll() is None]


def open_source(source):
    """`owner/name` on GitHub, an https address, or a file for tests. Redirects stay on https."""
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", source):
        source = "https://raw.githubusercontent.com/%s/HEAD/VERSION" % source
    if source.startswith("file:///") and os.environ.get("BLOODY_UPDATE_TEST") == "1":
        return open(source[7:], "rb")
    if not source.startswith("https://"):
        raise ValueError("the source must be owner/name or an https address")

    class Https(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            if not newurl.startswith("https://"):
                raise ValueError("a redirect left https")
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    req = urllib.request.Request(source, headers={"User-Agent": "bloodtype", "Cache-Control": "no-cache"})
    return urllib.request.build_opener(Https).open(req, timeout=20)


if __name__ == "__main__":
    try:
        App().loop()
    except (KeyboardInterrupt, BrokenPipeError):
        pass
