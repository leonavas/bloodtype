#!/usr/bin/env python3
"""pointer.py STEP... or, to keep the pointer in place between steps, pointer.py - with one step in each line: moves and clicks in the private desktop (zwlr_virtual_pointer_v1).
Steps: move X Y | click [left|right|middle] | wheel N | wait SECONDS. The size of the screen comes from DESK_SIZE."""
import os, socket, struct, sys, time

W, H = map(int, os.environ.get("DESK_SIZE", "1600x1000").split("x"))
s = socket.socket(socket.AF_UNIX)
s.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
if not os.environ["XDG_RUNTIME_DIR"].endswith("bloody-desk/run") and not os.environ.get("DESK_DIR"):
    sys.exit("pointer.py: only for the private desktop")


def send(obj, op, body=b""):
    s.sendall(struct.pack("<IHH", obj, op, 8 + len(body)) + body)


def text(x):
    b = x.encode() + b"\0"
    return struct.pack("<I", len(b)) + b + b"\0" * (-len(b) % 4)


def events(until):
    buf = b""
    while True:
        while len(buf) >= 8:
            obj, op, size = struct.unpack("<IHH", buf[:8])
            if len(buf) < size:
                break
            yield obj, op, buf[8:size]
            if obj == until:
                return
            buf = buf[size:]
        buf += s.recv(65536)


send(1, 1, struct.pack("<I", 2))
send(1, 0, struct.pack("<I", 3))
for obj, op, body in events(3):
    if obj == 2 and op == 0:
        name, n = struct.unpack("<II", body[:8])
        if body[8:8 + n - 1] == b"zwlr_virtual_pointer_manager_v1":
            send(2, 0, struct.pack("<I", name) + text("zwlr_virtual_pointer_manager_v1") + struct.pack("<II", 1, 4))
send(4, 0, struct.pack("<II", 0, 5))
now = lambda: int(time.monotonic() * 1000) & 0xffffffff
def steps():
    if sys.argv[1:] == ["-"]:
        for line in sys.stdin:
            yield line.split()
        return
    a = sys.argv[1:]
    while a:
        n = 1 + {"move": 2, "wheel": 1, "wait": 1}.get(a[0], int(a[0] == "click" and a[1:2] != [] and a[1] in ("left", "right", "middle")))
        yield a[:n]
        a = a[n:]


for a in steps():
    step = a.pop(0) if a else ""
    if step == "move":
        send(5, 1, struct.pack("<IIIII", now(), int(a.pop(0)), int(a.pop(0)), W, H))
        send(5, 4)
    elif step == "click":
        b = {"left": 0x110, "right": 0x111, "middle": 0x112}[a.pop(0) if a else "left"]
        for on in (1, 0):
            send(5, 2, struct.pack("<III", now(), b, on))
            send(5, 4)
            time.sleep(0.05)
    elif step == "wheel":
        n = int(a.pop(0))
        send(5, 5, struct.pack("<I", 0))
        send(5, 7, struct.pack("<IIii", now(), 0, -n * 15 * 256, -n))
        send(5, 4)
    elif step == "wait":
        time.sleep(float(a.pop(0)))
    time.sleep(0.08)
