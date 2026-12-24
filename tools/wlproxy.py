#!/usr/bin/env python3
"""wlproxy.py LISTEN TARGET: a Wayland socket in front of another. Hyprland binds xdg_wm_base 6 without
asking, and sway stops at 5; version 6 only adds one window state, so the bind is lowered on its way."""
import array, os, select, socket, struct, sys

FDS = 28 * 4


class Pipe:
    def __init__(self, client, target):
        self.c, self.registries, self.buf = client, set(), b""
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(target)

    def lower(self, data):
        """Whole messages only; the tail waits for the next read."""
        self.buf += data
        out, at = bytearray(self.buf), 0
        while len(out) - at >= 8:
            obj, word = struct.unpack_from("<II", out, at)
            size, op = word >> 16, word & 0xFFFF
            if size < 8 or len(out) - at < size:
                break
            if obj == 1 and op == 1:
                self.registries.add(struct.unpack_from("<I", out, at + 8)[0])
            elif obj in self.registries and op == 0:
                n = struct.unpack_from("<I", out, at + 12)[0]
                if bytes(out[at + 16:at + 16 + n - 1]) == b"xdg_wm_base":
                    v = at + 16 + (n + 3) // 4 * 4
                    struct.pack_into("<I", out, v, min(struct.unpack_from("<I", out, v)[0], 5))
            at += size
        self.buf = bytes(out[at:])
        return bytes(out[:at])


def move(src, dst, change):
    data, anc, _, _ = src.recvmsg(65536, socket.CMSG_SPACE(FDS))
    fds = array.array("i")
    for level, kind, raw in anc:
        if level == socket.SOL_SOCKET and kind == socket.SCM_RIGHTS:
            fds.frombytes(raw[: len(raw) - len(raw) % 4])
    if not data:
        return False
    data = change(data)
    if data or fds:
        n = dst.sendmsg([data], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, fds)] if fds else [])
        dst.sendall(data[n:])
    for fd in fds:
        os.close(fd)
    return True


listen, target = sys.argv[1:3]
top = socket.socket(socket.AF_UNIX)
top.bind(listen)
top.listen(8)
ends = {}
while True:
    for s in select.select([top, *ends], [], [])[0]:
        if s is top:
            p = Pipe(top.accept()[0], target)
            ends[p.c], ends[p.s] = p, p
            continue
        p = ends.get(s)
        if not p:
            continue
        try:
            alive = move(p.c, p.s, p.lower) if s is p.c else move(p.s, p.c, lambda d: d)
        except OSError:
            alive = False
        if not alive:
            for e in (p.c, p.s):
                ends.pop(e, None)
                e.close()
