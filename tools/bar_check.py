#!/usr/bin/env python3
"""bar_check.py SOCKET: the limits of the bar protocol, against an app in demo mode (see plugin/PROTOCOL.md)."""
import json, os, socket, sys, time

PATH = sys.argv[1]
bad = 0


def join():
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(2)
    s.connect(PATH)
    return s


def tell(s, **o):
    s.sendall((json.dumps(o) + "\n").encode())


def hear(s, kind, seconds=2):
    end, buf = time.time() + seconds, b""
    while time.time() < end:
        try:
            got = s.recv(65536)
        except socket.timeout:
            break
        if not got:
            return "closed"
        buf += got
        for line in buf.split(b"\n")[:-1]:
            x = json.loads(line)
            if x["e"] == kind:
                return x
        buf = buf.split(b"\n")[-1]
    return None


def gone(s):
    try:
        while s.recv(65536):
            pass
        return True
    except (ConnectionError, BrokenPipeError):
        return True
    except socket.timeout:
        return False


def check(name, ok):
    global bad
    bad += not ok
    print("ok  " if ok else "FAIL", name)


a = join()
tell(a, op="hello", v=1)
check("hello", hear(a, "hello")["v"] == 1)
check("state after hello", isinstance(hear(a, "state"), dict))
a.sendall(b"not json\n")
check("not JSON gets an error, and the client stays", hear(a, "error")["text"] == "not JSON")
tell(a, op="nothing")
check("unknown request", "unknown" in hear(a, "error")["text"])
tell(a, op="pause", minutes=0)
check("pause of 0 minutes", hear(a, "error") is not None)
tell(a, op="read", link="bloody:none/x")
check("read of a chat that is not there", hear(a, "error") is not None)
tell(a, op="open", link="x" * 5000)
check("link that is too long", hear(a, "error") is not None)
a.sendall(b"[" * 200 + b"\n")
check("deep JSON", hear(a, "error") is not None)
tell(a, op="card", open=True, rows=9999, messages=9999, quiet=True, mentionsOnly=False, threads=True, reactions=True)
x = hear(a, "card")
check("at most 20 rows and 5 messages", x and len(x["rows"]) <= 20 and all(len(r["messages"]) <= 5 for r in x["rows"]))
check("a card line under 256 KiB", len(json.dumps(x)) < 262144)

b = join()
tell(b, op="hello", v=99)
check("another version gets an error and the door", hear(b, "error") is not None and gone(b))

c = join()
try:
    c.sendall(b"x" * 40000)
    c.sendall(b"x" * 40000)
except OSError:
    pass
check("a line over 16 KiB ends the client", gone(c))

d = join()
check("card before hello", (tell(d, op="card", open=True), hear(d, "error"))[1] is not None)
d.close()

time.sleep(0.2)
many = [join() for _ in range(12)]
live = 0
for s in many:
    try:
        tell(s, op="status")
        live += isinstance(hear(s, "status", 1), dict)
    except OSError:
        pass
check(f"at most 8 clients ({live} more got in beside the first)", live == 7)
for s in many:
    s.close()
time.sleep(0.2)

slow = join()
slow.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 2048)
tell(slow, op="hello", v=1)
try:
    slow.settimeout(0.2)
    for _ in range(40000):
        slow.sendall(b'{"op":"status"}\n')
except OSError:
    pass
t = time.time()
tell(a, op="status")
r = hear(a, "status", 3)
took = time.time() - t
check(f"a client that does not read does not hold the others ({took * 1000:.0f} ms)", isinstance(r, dict) and took < 1)
mode = os.stat(PATH).st_mode & 0o777, os.stat(os.path.dirname(PATH)).st_mode & 0o777
check(f"folder only for this user ({mode[1]:o})", mode[1] == 0o700)
sys.exit(1 if bad else 0)
