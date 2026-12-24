#!/usr/bin/env python3
"""Drivers de merge do git: merge.py matrix|workspace|review BASE NOSSO DELES (grava em NOSSO)."""
import re, sys

RANK = {"todo": 0, "done": 1, "na": 2, "ok": 3}


def matrix(base, ours, theirs):
    def load(p):
        lines = open(p).read().splitlines()
        return lines[0], {l.split("\t")[0]: l.split("\t")[1:] for l in lines[1:]}
    (_, b), (head, o), (_, t) = load(base), load(ours), load(theirs)
    out = []
    for k in [*o, *(k for k in t if k not in o)]:
        x, y, z = o.get(k), t.get(k), b.get(k)
        if x is None or y is None:
            row = x or y
        elif x == y or y == z:
            row = x
        elif x == z:
            row = y
        else:
            row = x if RANK[x[1]] >= RANK[y[1]] else y
            notes = [n for n in dict.fromkeys((x[2], y[2])) if n]
            row = [row[0], row[1], " / ".join(notes)]
        out.append("\t".join([k, *row]))
    return head + "\n" + "\n".join(out) + "\n"


def workspace(base, ours, theirs):
    def load(p):
        return re.findall(r'"([^"]+)"', open(p).read())
    b, o, t = load(base), load(ours), load(theirs)
    keep = [m for m in o if m in t or m not in b]
    keep += [m for m in t if m not in o and m not in b]
    return "Workspace { members: [" + ", ".join(f'"{m}"' for m in keep) + "] }\n"


def review(base, ours, theirs):
    def rows(p):
        lines = open(p).read().splitlines()
        return lines, {m[1]: l for l in lines if (m := re.match(r"\| ([NC]\d+) \|", l))}
    (_, b), (lines, o), (theirs_all, t) = rows(base), rows(ours), rows(theirs)
    out = []
    for l in lines:
        m = re.match(r"\| ([NC]\d+) \|", l)
        x = t.get(m[1]) if m else None
        if x and x != l and x != b.get(m[1]):
            if l == b.get(m[1]):
                l = x
            else:
                last = lambda r: r.rstrip(" |").rsplit(" | ", 1)
                l = f"{last(l)[0]} | {last(l)[1]} / {last(x)[1]} |"
        out.append(l)
    known = set(lines) | set(open(base).read().splitlines())
    out += [l for l in theirs_all if l and l not in known and not re.match(r"\| [NC]\d+ \|", l)]
    return "\n".join(out) + "\n"


kind, base, ours, theirs = sys.argv[1:5]
text = {"matrix": matrix, "workspace": workspace, "review": review}[kind](base, ours, theirs)
open(ours, "w").write(text)
