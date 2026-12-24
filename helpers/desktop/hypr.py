"""Where the window is on Hyprland: born in the special workspace, put away, brought back, focused.

Everything asks Hyprland at the moment it acts. Each request has its Lua form and its hyprlang form."""
import json
import os
import re
import secrets
import socket

QUIET = "suppress_event = \"activate activatefocus\""


def text(s):
    return '"' + re.sub(r"[\x00-\x1f]", "", re.sub(r'(["\\])', r"\\\1", str(s))) + '"'


def special(name):
    return name if re.fullmatch(r"[A-Za-z0-9_-]{1,32}", name or "") else "scratchpad"


class Hyprland:
    def __init__(self):
        sign = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
        self.dir = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/nonexistent"), "hypr", sign)
        self.on = bool(sign) and os.path.exists(self.dir + "/.socket.sock")
        self.lua, self.events, self.buf = False, None, b""
        if not self.on:
            return
        try:
            self.lua = self.json("status").get("configProvider") == "lua"
            self.events = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.events.connect(self.dir + "/.socket2.sock")
            self.events.setblocking(False)
        except (OSError, ValueError, AttributeError):
            self.events = None

    def ask(self, request):
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(1)
        with s:
            s.connect(self.dir + "/.socket.sock")
            s.sendall(request.encode())
            out = b""
            while len(out) < 4 << 20:
                got = s.recv(65536)
                if not got:
                    break
                out += got
        return out.decode("utf-8", "replace")

    def json(self, what):
        return json.loads(self.ask("j/" + what))

    def do(self, lua, legacy):
        try:
            self.ask("/dispatch " + (lua if self.lua else legacy))
        except OSError:
            pass

    def read(self):
        """Lines of the event socket, as (name, data)."""
        try:
            got = self.events.recv(65536)
        except BlockingIOError:
            return []
        if not got:
            raise OSError("Hyprland closed")
        self.buf = (self.buf + got)[-(1 << 20):]
        *lines, self.buf = self.buf.split(b"\n")
        return [tuple((x.decode("utf-8", "replace").partition(">>") + ("",))[0:3:2]) for x in lines]


class Window:
    """`send` tells the app; `later(ms, f)` runs f after a time and gives a function that cancels it."""

    def __init__(self, hypr, send, later):
        self.h, self.send, self.later = hypr, send, later
        self.pid, self.cls, self.icon = os.getppid(), "bloody-chat", ""
        self.o = {"special": "scratchpad", "in_special": False, "hide": True, "foreground": True}
        self.address, self.other, self.title = "", "", ""
        self.launching, self.foreground, self.back = False, True, ""
        self.place, self.ticks, self.told, self.soon = "", 0, None, None
        self.active_told = False

    @property
    def name(self):
        return special(self.o["special"])

    @property
    def ws(self):
        return "special:" + self.name

    def ours(self):
        try:
            for c in self.h.json("clients"):
                if c.get("pid") == self.pid and c.get("class") == self.cls and c.get("mapped", True):
                    return c
        except (OSError, ValueError):
            pass
        return None

    def monitor(self):
        try:
            for m in self.h.json("monitors"):
                if m.get("focused"):
                    return m
        except (OSError, ValueError):
            pass
        return {}

    def active(self):
        try:
            return self.h.json("activewindow").get("pid") == self.pid
        except (OSError, ValueError, AttributeError):
            return False

    def open_special(self):
        return (self.monitor().get("specialWorkspace") or {}).get("name", "")

    # ---- requests to Hyprland
    def move(self, c, where, silent):
        at = "address:" + c["address"]
        self.h.do("hl.dsp.window.move({ window = %s, workspace = %s%s })" % (text(at), text(where), ", silent = true" if silent else ""),
                  "%s %s,%s" % ("movetoworkspacesilent" if silent else "movetoworkspace", where, at))

    def flip(self):
        self.h.do("hl.dsp.workspace.toggle_special(%s)" % text(self.name), "togglespecialworkspace " + self.name)

    def focus(self, address):
        self.h.do("hl.dsp.focus({ window = %s })" % text("address:" + address), "focuswindow address:" + address)

    def tag(self, address):
        if self.icon:
            t = "+icon:" + self.icon
            self.h.do("hl.dsp.window.tag({ tag = %s, window = %s })" % (text(t), text("address:" + address)), "tagwindow %s address:%s" % (t, address))

    def rule(self, on):
        """A named rule for a title that no other window will have. In hyprlang it cannot be taken back, but its title never comes again."""
        fg = self.foreground
        try:
            if self.h.lua:
                spec = ["name = " + text("bloody-chat-launch-" + ("fg" if fg else "bg")), "enabled = " + ("true" if on else "false"),
                        "match = { class = %s, title = %s }" % (text("^" + self.cls + "$"), text("^" + self.title + "$")),
                        "workspace = " + text(self.ws + ("" if fg else " silent"))]
                if not fg:
                    spec += ["no_initial_focus = true", "focus_on_activate = false", QUIET]
                self.h.ask("eval hl.window_rule({ " + ", ".join(spec) + " })")
            elif on:
                ws, cls, title = self.ws + ("" if fg else " silent"), "^(" + self.cls + ")$", "^(" + self.title + ")$"
                rules = ["keyword windowrule workspace %s%s, match:class %s, match:title %s" % (ws, "" if fg else ", no_initial_focus on", cls, title),
                         "keyword windowrulev2 workspace %s, class:%s, title:%s" % (ws, cls, title)]
                if not fg:
                    rules.append("keyword windowrulev2 noinitialfocus, class:%s, title:%s" % (cls, title))
                self.h.ask("[[BATCH]]" + ";".join(rules))
        except OSError:
            pass

    # ---- what the app asks for
    def do(self, op, mapped, focused):
        if op == "toggle":
            if not mapped:
                return self.launch(self.o["foreground"])
            if (self.told and self.told[1] and self.active()) if self.h.on else focused:
                if not self.o["hide"]:
                    return self.do("show", mapped, focused)
                if not self.h.on:
                    return self.send(e="unmap")
                return self.park()
            return self.do("show", mapped, focused)
        if op == "launch":
            return None if mapped else self.launch(self.o["foreground"])
        if op == "show":
            if not mapped:
                return self.launch(True)
            self.bring()
        elif op == "hide":
            self.end()
            self.send(e="unmap")
        elif op == "normal":
            self.o["in_special"] = False
            c = self.ours()
            if c and self.placed(c) == self.ws:
                self.to_active(c)
                self.later(250, self.unpark)
            else:
                self.raise_soon()

    def bring(self):
        c = self.ours()
        if not c:
            return
        parked = self.placed(c) == self.ws
        if self.o["in_special"]:
            if not parked:
                self.move(c, self.ws, False)
            elif self.open_special() != self.ws:
                self.flip()
        elif parked:
            self.to_active(c)
        self.raise_soon()

    def launch(self, foreground):
        if self.launching:
            return
        self.foreground, self.back, self.place = foreground, self.other, ""
        if not self.h.on:
            return self.send(e="map", title="", stowing=False) if foreground else self.send(e="stay")
        if foreground and not self.o["in_special"]:
            self.title = ""
            self.send(e="map", title="", stowing=False)
        else:
            self.title = "bloody-chat-launch-" + secrets.token_hex(4)
            self.rule(True)
            self.send(e="map", title=self.title, stowing=not foreground)
        self.launching, self.ticks = True, 0
        self.later(50, self.look)

    def look(self):
        if not self.launching:
            return
        c = self.ours()
        self.ticks += 1
        if not c and self.ticks < 60:
            return self.later(50, self.look)
        self.end()
        if not c:
            return self.send(e="settled")
        self.address = c["address"]
        self.tag(self.address)
        there = self.placed(c) == self.ws
        if not self.foreground:
            if there:
                self.later(300, lambda: self.send(e="settled"))
            else:
                self.move(c, self.ws, True)
                self.later(200, self.repair)
            return
        self.send(e="settled")
        if self.o["in_special"] and not there:
            self.move(c, self.ws, False)
        self.raise_soon()

    def end(self):
        if self.title:
            self.rule(False)
        self.title, self.launching = "", False

    def repair(self):
        """The rule missed: the window took the focus on its way. The scratchpad closes and the last window gets it back."""
        if self.open_special() == self.ws:
            self.flip()
        if self.back:
            self.focus(self.back)
        self.later(300, lambda: self.send(e="settled"))

    def park(self):
        c = self.ours()
        if not c:
            return
        if self.placed(c) == self.ws and self.open_special() == self.ws:
            return self.flip()
        back, was = self.other, self.open_special() == self.ws
        self.move(c, self.ws, True)

        def after():
            """With nothing else to focus, Hyprland follows the window and opens the scratchpad."""
            if not was and self.open_special() == self.ws:
                self.flip()
            if back:
                self.focus(back)
        self.later(60, after)

    def unpark(self):
        if self.open_special() == self.ws:
            self.flip()
        self.raise_soon()

    def to_active(self, c):
        name = (self.monitor().get("activeWorkspace") or {}).get("name", "")
        if name and not name.startswith("special:"):
            self.move(c, name, False)

    def placed(self, c):
        return (c.get("workspace") or {}).get("name", "")

    def raise_soon(self):
        def go():
            c = self.ours()
            if c:
                self.focus(c["address"])
                self.tag(c["address"])
        self.later(150, go)

    # ---- what Hyprland says
    def heard(self, name, data):
        if name == "activewindowv2":
            if ("0x" + data.strip() == self.address and self.told and self.told[1]) != self.active_told:
                name = "focus"
            a = "0x" + data.strip()
            if len(a) > 2 and a != self.address:
                self.later(0, lambda: self.remember(a))
        if name == "openwindow" and data.split(",")[2:3] == [self.cls] and not self.launching:
            self.later(20, self.adopt)
        if name in ("focus", "openwindow", "closewindow", "movewindowv2", "activespecial", "workspacev2", "focusedmon", "moveworkspacev2"):
            if self.soon:
                self.soon()
            self.soon = self.later(80, self.tell)

    def adopt(self):
        c = self.ours()
        if c:
            self.address = c["address"]
            self.tag(c["address"])

    def remember(self, address):
        try:
            for c in self.h.json("clients"):
                if c.get("address") == address and c.get("pid") != self.pid and not self.placed(c).startswith("special:"):
                    self.other = address
        except (OSError, ValueError):
            pass

    def tell(self):
        self.soon = None
        c = self.ours()
        self.address = c["address"] if c else ""
        at = self.placed(c) if c else ""
        parked = at == self.ws
        shown = False
        if c:
            try:
                for m in self.h.json("monitors"):
                    shown = shown or at in ((m.get("activeWorkspace") or {}).get("name"), (m.get("specialWorkspace") or {}).get("name"))
            except (OSError, ValueError):
                shown = True
        self.active_told = bool(c) and shown and self.active()
        now = (parked, shown, self.active_told)
        if now != self.told:
            self.told = now
            self.send(e="placed", parked=parked, shown=shown, focused=self.active_told)
