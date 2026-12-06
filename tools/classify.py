#!/usr/bin/env python3
"""Подбор кодов классификатора (classifier/README.md).

    python3 tools/classify.py find func тестирование решений   # коды, где в названии есть все слова (ru или en)
    python3 tools/classify.py show func 20808                  # путь от корня и дети

Нужен pyyaml.
"""
import pathlib
import sys

import yaml

CLS = pathlib.Path(__file__).resolve().parent.parent / "classifier"


def axis(a):
    return {it["code"]: it for it in yaml.safe_load((CLS / f"{a}.yaml").read_text())["items"]}


def parents(it):
    p = it.get("parent")
    return [] if p is None else p if isinstance(p, list) else [p]


def path(codes, c):
    chain, cur = [], codes[c]
    while cur:
        chain.append(cur)
        ps = parents(cur)
        cur = codes.get(ps[0]) if ps else None
    return " → ".join(f"{x['code']} {x['ru']}" for x in reversed(chain))


def line(it):
    note = f" – {it['note']}" if it.get("note") else ""
    gone = " [снят]" if it.get("withdrawn") else ""
    return f"{it['code']:<12} {it['ru']}{note}{gone}\n{'':<12} {it['en']}"


def main():
    if len(sys.argv) < 4 or sys.argv[1] not in ("find", "show"):
        sys.exit(__doc__)
    cmd, a, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    codes = axis(a)
    if cmd == "find":
        words = [w.lower() for w in rest]
        hits = [it for it in codes.values() if all(w in (it["ru"] + " " + it["en"]).lower() for w in words)]
        for it in hits[:40]:
            print(path(codes, it["code"]))
        if len(hits) > 40:
            print(f"… ещё {len(hits) - 40}; уточните слова")
        return
    c = rest[0]
    if c not in codes:
        sys.exit(f"кода {c} нет в оси {a}")
    print(path(codes, c))
    print(line(codes[c]))
    for it in codes.values():
        if c in parents(it):
            print("  └", line(it).replace("\n", "\n    "))


if __name__ == "__main__":
    main()
