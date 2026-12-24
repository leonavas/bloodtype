#!/usr/bin/env python3
"""Copia para o Bloody Chat as contas do Slack que estão no omaslack.

O omaslack não muda. Token e cookie vão do keyring para o keyring: nunca para a tela, argumentos ou arquivos.
Feche o Bloody Chat antes. --dry-run só mostra o que faria.
"""
import json, os, stat, subprocess, sys, tempfile

HOME = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
OLD, NEW = os.path.join(HOME, "omaslack", "accounts.json"), os.path.join(HOME, "bloody-chat", "accounts.json")
KEEP = ("teamId", "domain", "name", "userId", "icon")


def tool(verb, app, team, extra=(), data=b""):
    return subprocess.run(["secret-tool", verb, *extra, "application", app, "team", team], input=data, capture_output=True, timeout=120)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)["accounts"]
    except FileNotFoundError:
        return []


def main():
    dry = "--dry-run" in sys.argv
    mine, ok = load(NEW), 0
    for a in load(OLD):
        team, name = a.get("teamId", ""), a.get("name", "?")
        if not (team.isascii() and team.isalnum()):
            print("ignorada: conta sem id válido"); continue
        if any(x["teamId"] == team for x in mine):
            print(f"{name}: já está no Bloody Chat"); continue
        if a.get("vault") != "keyring":
            print(f"{name}: a sessão não está no keyring; entre pela janela de login"); continue
        if dry:
            print(f"{name}: seria importada"); continue
        got = tool("lookup", "omaslack", team)
        if got.returncode or not got.stdout:
            print(f"{name}: não achei a sessão no keyring"); continue
        put = tool("store", "bloody-chat", team, [f"--label=Bloody Chat: {name}"], got.stdout)
        if put.returncode or tool("lookup", "bloody-chat", team).stdout != got.stdout:
            print(f"{name}: o keyring não guardou a cópia"); continue
        mine.append({**{k: a[k] for k in KEEP if k in a}, "vault": "keyring"})
        ok += 1
        print(f"{name}: importada")
    if ok:
        folder = os.path.dirname(NEW)
        os.makedirs(folder, mode=0o700, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"accounts": mine}, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, NEW)


main()
