"""The part of D-Bus that desktop notifications need, over the session socket, with the standard library only.

The text of a message must not go on a command line, where every user of the machine can read it: that is why
this is not a call to notify-send."""
import os
import socket
import struct
import urllib.parse

LIMIT = 1 << 20


class Variant:
    def __init__(self, sig, value):
        self.sig, self.value = sig, value


class Writer:
    def __init__(self):
        self.b = bytearray()

    def pad(self, n):
        while len(self.b) % n:
            self.b.append(0)

    def put(self, sig, value):
        at = 0
        for one in split(sig):
            self.one(one, value[at])
            at += 1

    def one(self, sig, v):
        k = sig[0]
        if k == "y":
            self.b.append(v)
        elif k == "b":
            self.pad(4); self.b += struct.pack("<I", 1 if v else 0)
        elif k in "iu":
            self.pad(4); self.b += struct.pack("<" + k.replace("u", "I"), v)
        elif k in "so":
            raw = v.replace("\0", "").encode("utf-8", "replace")
            self.pad(4); self.b += struct.pack("<I", len(raw)) + raw + b"\0"
        elif k == "g":
            raw = v.encode(); self.b.append(len(raw)); self.b += raw + b"\0"
        elif k == "v":
            self.one("g", v.sig); self.one(v.sig, v.value)
        elif k == "a":
            self.pad(4)
            size = len(self.b)
            self.b += b"\0\0\0\0"
            inner = sig[1:]
            self.pad(8 if inner[0] == "{" else 1 if inner[0] in "yg" else 4)
            start = len(self.b)
            if inner[0] == "{":
                pair = split(inner[1:-1])
                for key, val in v.items():
                    self.pad(8); self.one(pair[0], key); self.one(pair[1], val)
            else:
                for x in v:
                    self.one(inner, x)
            struct.pack_into("<I", self.b, size, len(self.b) - start)
        else:
            raise ValueError(sig)


def split(sig):
    out, i = [], 0
    while i < len(sig):
        j = i
        while sig[j] == "a":
            j += 1
        if sig[j] in "({":
            depth, k = 0, j
            while True:
                depth += (sig[k] in "({") - (sig[k] in ")}")
                k += 1
                if depth == 0:
                    break
            out.append(sig[i:k]); i = k
        else:
            out.append(sig[i:j + 1]); i = j + 1
    return out


class Reader:
    def __init__(self, data, little=True):
        self.d, self.at, self.e = data, 0, "<" if little else ">"

    def pad(self, n):
        self.at += -self.at % n

    def num(self, fmt, size):
        self.pad(size)
        v = struct.unpack_from(self.e + fmt, self.d, self.at)[0]
        self.at += size
        return v

    def one(self, sig):
        k = sig[0]
        if k == "y":
            return self.num("B", 1)
        if k == "b":
            return bool(self.num("I", 4))
        if k in "iu":
            return self.num(k.replace("u", "I"), 4)
        if k in "xt":
            return self.num("q" if k == "x" else "Q", 8)
        if k == "d":
            return self.num("d", 8)
        if k in "nq":
            return self.num("h" if k == "n" else "H", 2)
        if k in "sog":
            n = self.num("B", 1) if k == "g" else self.num("I", 4)
            raw = bytes(self.d[self.at:self.at + n])
            self.at += n + 1
            return raw.decode("utf-8", "replace")
        if k == "v":
            return self.one(self.one("g"))
        if k == "(":
            self.pad(8)
            return [self.one(x) for x in split(sig[1:-1])]
        if k == "a":
            n = self.num("I", 4)
            inner = sig[1:]
            self.pad(8 if inner[0] in "({xtd" else 1)
            end, out = self.at + n, []
            while self.at < end:
                if inner[0] == "{":
                    self.pad(8); out.append([self.one(x) for x in split(inner[1:-1])])
                else:
                    out.append(self.one(inner))
            return out
        raise ValueError(sig)


def address():
    for part in os.environ.get("DBUS_SESSION_BUS_ADDRESS", "").split(";"):
        kind, _, rest = part.partition(":")
        if kind != "unix":
            continue
        pairs = dict(p.split("=", 1) for p in rest.split(",") if "=" in p)
        if "path" in pairs:
            return urllib.parse.unquote(pairs["path"])
        if "abstract" in pairs:
            return "\0" + urllib.parse.unquote(pairs["abstract"])
    return os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/nonexistent"), "bus")


class Bus:
    def __init__(self):
        self.serial, self.buf, self.calls = 0, bytearray(), {}
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.settimeout(3)
        self.s.connect(address())
        self.s.sendall(b"\0AUTH EXTERNAL " + str(os.getuid()).encode().hex().encode() + b"\r\n")
        line = b""
        while not line.endswith(b"\r\n"):
            got = self.s.recv(256)
            if not got or len(line) > 4096:
                raise OSError("no answer from the bus")
            line += got
        if not line.startswith(b"OK"):
            raise OSError("the bus refused the sign-in")
        self.s.sendall(b"BEGIN\r\n")
        self.call("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "Hello")

    def fileno(self):
        return self.s.fileno()

    def call(self, dest, path, iface, member, sig="", args=(), then=None):
        self.serial += 1
        w = Writer()
        w.put(sig, args)
        h = Writer()
        h.b += struct.pack("<cBBBII", b"l", 1, 0 if then else 1, 1, len(w.b), self.serial)
        fields = [(1, "o", path), (2, "s", iface), (3, "s", member), (6, "s", dest)]
        if sig:
            fields.append((8, "g", sig))
        size = len(h.b)
        h.b += b"\0\0\0\0"
        for code, kind, v in fields:
            h.pad(8); h.b.append(code); h.one("v", Variant(kind, v))
        struct.pack_into("<I", h.b, size, len(h.b) - size - 4)
        h.pad(8)
        if then:
            self.calls[self.serial] = then
        self.s.sendall(h.b + w.b)

    def listen(self, iface):
        self.call("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "AddMatch", "s",
                  ["type='signal',interface='" + iface + "'"])

    def ready(self):
        """Signals that came, as (interface, member, arguments). Answers go to their own function."""
        got = self.s.recv(65536)
        if not got:
            raise OSError("the bus closed")
        self.buf += got
        out = []
        while len(self.buf) >= 16:
            little = self.buf[0:1] == b"l"
            e = "<" if little else ">"
            body, _, fields = struct.unpack_from(e + "III", self.buf, 4)
            head = 16 + fields
            head += -head % 8
            if head + body > LIMIT:
                raise OSError("a message of the bus is too long")
            if len(self.buf) < head + body:
                break
            raw = bytes(self.buf[:head + body])
            del self.buf[:head + body]
            r = Reader(raw, little)
            r.at = 12
            info = {code: v for code, v in r.one("a(yv)")}
            args = []
            if 8 in info:
                b = Reader(raw[head:], little)
                args = [b.one(x) for x in split(info[8])]
            if raw[1] == 4:
                out.append((info.get(2, ""), info.get(3, ""), args))
            elif raw[1] in (2, 3):
                then = self.calls.pop(info.get(5), None)
                if then:
                    then(raw[1] == 2, args)
        return out
