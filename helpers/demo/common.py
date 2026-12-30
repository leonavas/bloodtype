"""Relógio, laço de eventos, falhas e roteiro usados pelos dois processos falsos."""

import argparse
import hashlib
import heapq
import json
import os
import queue
import random
import sys
import threading
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "media"


def no_network(event, args):
    if event in ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
        raise PermissionError("o demo nunca abre conexão de rede")


sys.addaudithook(no_network)


def env(name, default):
    return os.environ.get("BLOODY_DEMO_" + name, default)


def flag(name):
    return env(name, "") not in ("", "0")


def arguments(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--script", action="append", default=[s for s in env("SCRIPT", "").split(os.pathsep) if s], help="arquivo JSONL com eventos no tempo")
    p.add_argument("--seed", type=int, default=int(env("SEED", "1")))
    p.add_argument("--clock", type=float, default=float(env("CLOCK", "0")), help="epoch fixo: o relógio só anda com o roteiro")
    p.add_argument("--speed", type=float, default=float(env("SPEED", "1")), help="multiplica o tempo; 0 executa tudo na hora")
    p.add_argument("--cast", default=env("CAST", ""), choices=["", "dexter"], help="outro elenco: pessoas e conversas")
    p.add_argument("--latency", type=float, default=float(env("LATENCY", "40")), help="espera média de uma resposta de rede, em ms")
    p.add_argument("--bulk-chats", type=int, default=int(env("BULK_CHATS", "0")))
    p.add_argument("--bulk-messages", type=int, default=int(env("BULK_MESSAGES", "0")), help="mensagens na primeira conversa de volume")
    p.add_argument("--bulk-people", type=int, default=int(env("BULK_PEOPLE", "0")))
    return p


INSTANT = -1e9


class Loop:
    """Uma linha de execução: comandos do stdin e tarefas agendadas, na ordem."""

    def __init__(self, opt):
        self.opt = opt
        self.rnd = random.Random(opt.seed)
        self.heap = []
        self.seq = 0
        self.t0 = time.monotonic()
        self.fixed = opt.clock > 0
        self.scripted = 0.0
        self.virtual = 0.0
        self.inbox = queue.Queue()

    def now(self):
        return self.opt.clock + self.scripted if self.fixed else time.time()

    def elapsed(self):
        return (time.monotonic() - self.t0) * (self.opt.speed or 1)

    def at(self, delay, fn, background=False, scripted=None):
        """`background`: tarefa sem fim (QR, expiração) que o --speed 0 não adianta."""
        self.seq += 1
        due = self.elapsed() + max(0, delay)
        if self.opt.speed == 0 and not background:
            due = INSTANT + (scripted if scripted is not None else self.virtual + max(0, delay))
        heapq.heappush(self.heap, (due, self.seq, fn, scripted))

    def net(self, factor=1.0):
        base = self.opt.latency / 1000 * factor
        return base if self.fixed or not base else base * self.rnd.uniform(0.5, 1.6)

    def due(self):
        while self.heap and self.heap[0][0] <= self.elapsed():
            due, _, fn, scripted = heapq.heappop(self.heap)
            if due < 0:
                self.virtual = max(self.virtual, due - INSTANT)
            if scripted is not None:
                self.scripted = max(self.scripted, scripted)
            try:
                fn()
            except Exception:
                log(traceback.format_exc())

    def reader(self):
        for line in sys.stdin.buffer:
            self.inbox.put(line)
        self.inbox.put(None)

    def run(self, handle):
        threading.Thread(target=self.reader, daemon=True).start()
        while True:
            self.due()
            wait = max(0.0, (self.heap[0][0] - self.elapsed()) / (self.opt.speed or 1)) if self.heap else None
            try:
                line = self.inbox.get(timeout=wait)
            except queue.Empty:
                continue
            if line is None:
                return
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if isinstance(msg, dict):
                handle(msg)


class Faults:
    """Falhas pedidas pelo roteiro, gastas a cada comando que combina."""

    def __init__(self):
        self.list = []

    def add(self, name, mode, times=1, **extra):
        self.list.append({"name": name, "mode": mode, "times": times, **extra})

    def take(self, name):
        for f in self.list:
            if f["name"] in (name, "*") and f["times"] != 0:
                f["times"] -= 1
                return f
        return None


def read_script(paths):
    out = []
    for path in paths:
        p = Path(path)
        if not p.exists():
            p = HERE / "scripts" / path
        for n, line in enumerate(p.read_text("utf-8").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith(("#", "//")):
                continue
            try:
                step = json.loads(line)
                step["at"] = float(step.get("at", 0))
                step["do"]
            except (ValueError, KeyError, TypeError) as e:
                sys.exit("%s:%d: %s" % (p, n, e))
            out.append(step)
    return sorted(out, key=lambda s: s["at"])


def digest(*parts):
    return hashlib.sha256("\0".join(map(str, parts)).encode()).hexdigest()


_lock = threading.Lock()


def write_line(text):
    try:
        with _lock:
            sys.stdout.buffer.write(text.encode("utf-8", "replace") + b"\n")
            sys.stdout.buffer.flush()
    except (BrokenPipeError, ValueError):
        os._exit(0)


def log(*args):
    print("demo:", *args, file=sys.stderr, flush=True)
