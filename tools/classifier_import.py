#!/usr/bin/env python3
"""Сборка осей классификатора из открытых источников (classifier/README.md).

  classifier_import.py pcf  <PCF Cross-Industry 7.4.pdf> <ru.json>   > classifier/func.yaml
  classifier_import.py isic <ISIC_Rev_4_english_structure.Txt> <okved2.json>  > classifier/ind.yaml
  classifier_import.py isco <ISCO-08 EN Structure and definitions.xlsx> <okz.xlsx>  > classifier/role.yaml
  classifier_import.py iptc <mediatopic.json> <ru.json | classifier/topic.yaml>  > classifier/topic.yaml

Источники и где взять – в classifier/README.md. ru.json для PCF – {"<номер элемента>": "<название по-русски>"}, для
IPTC – {"<код темы>": "<название по-русски>"}; mediatopic.json – https://cv.iptc.org/newscodes/mediatopic/?format=json&lang=x-all
Нужны pypdf (pcf) и openpyxl (isco).
"""
import csv
import json
import re
import sys


def q(s):
    return json.dumps(s, ensure_ascii=False)


def emit(head, items):
    out = [head.rstrip()]
    out.append("items:")
    for it in items:
        parts = []
        for k in ("code", "parent", "num", "okz", "en", "ru"):
            if it.get(k) is not None:
                v = it[k]
                parts.append(f"{k}: " + (("[" + ", ".join(q(x) for x in v) + "]") if isinstance(v, list) else q(v)))
        out.append("  - {" + ", ".join(parts) + "}")
    sys.stdout.write("\n".join(out) + "\n")


# --- PCF --------------------------------------------------------------------------------------------------------------

def pcf_elements(pdf):
    import pypdf
    lines = "\n".join(p.extract_text() for p in pypdf.PdfReader(pdf).pages).splitlines()
    start = next(i for i, l in enumerate(lines) if re.match(r"^1\.0 Develop Vision and Strategy", l.strip()))
    skip = re.compile(r"(Permission granted to photocopy|ALL RIGHTS RESERVED|^PROCESS CLASSIFICATION FRAMEWORK|"
                      r"^Version \d|^\d+$|^APQC’S PROCESS)")
    head = re.compile(r"^(\d+\.\d+(?:\.\d+)*)\.?\s+(.*)$")
    items, cur = [], None
    for raw in lines[start:]:
        l = raw.strip()
        if not l or skip.search(l):
            continue
        m = head.match(l)
        if m:
            if cur:
                items.append(cur)
            cur = {"num": m.group(1), "text": m.group(2)}
        elif cur:
            cur["text"] += " " + l
    if cur:
        items.append(cur)
    out, seen = [], set()
    for it in items:
        if it["num"] in seen:  # в источнике 11.1.3.5 напечатан дважды
            continue
        seen.add(it["num"])
        t = re.sub(r"\s+", " ", it["text"]).strip()
        m = re.search(r"\(\s*(\d{5})\)", t)
        if not m:
            sys.exit(f"pcf: у {it['num']} нет номера элемента")
        out.append({"num": it["num"], "code": m.group(1), "en": t[:m.start()].strip()})
    return out


def pcf_parent(num):
    p = num.split(".")
    if len(p) == 2:
        return None if p[1] == "0" else p[0] + ".0"
    return ".".join(p[:-1])


def pcf(pdf, ru_path):
    els = pcf_elements(pdf)
    if ru_path.endswith(".yaml"):  # перевод из текущей оси: новый импорт сохраняет прежние названия
        import yaml
        ru = {it["code"]: it["ru"] for it in yaml.safe_load(open(ru_path, encoding="utf-8"))["items"]}
    else:
        ru = json.load(open(ru_path, encoding="utf-8"))
    missing = [c["qcode"] for c in src["conceptSet"] if not c.get("retired") and c["qcode"].split(":", 1)[1] not in ru]
    if missing:
        sys.exit(f"нет перевода для {len(missing)} тем, например {missing[:5]} – добавьте в ru.json")
    by_num = {e["num"]: e for e in els}
    missing = [e["num"] for e in els if not ru.get(e["num"])]
    if missing:
        sys.exit(f"pcf: нет русского названия у {len(missing)}: {missing[:10]}")
    items, by_code = [], {}
    for e in els:
        pn = pcf_parent(e["num"])
        parent = by_num[pn]["code"] if pn else None
        if e["code"] in by_code:  # один элемент APQC в двух местах дерева
            it = by_code[e["code"]]
            it["parent"] = (it["parent"] if isinstance(it["parent"], list) else [it["parent"]]) + [parent]
            it["num"] = (it["num"] if isinstance(it["num"], list) else [it["num"]]) + [e["num"]]
            continue
        it = {"code": e["code"], "parent": parent, "num": e["num"], "en": e["en"], "ru": ru[e["num"]]}
        by_code[e["code"]] = it
        items.append(it)
    emit("""# Ось «Функция бизнеса» – APQC Process Classification Framework, Cross-Industry, версия 7.4 (август 2024).
# Код – постоянный пятизначный номер элемента APQC; num – место в дереве PCF; ru – перевод федерации.
#
# APQC’s Process Classification Framework® (PCF) is an open standard developed by APQC, a nonprofit that promotes
# benchmarking and best practices worldwide. The PCF is intended to facilitate organizational improvement through
# process management and benchmarking, regardless of industry, size, or geography. To download the full PCF or
# industry-specific versions of the PCF, as well as associated measures and benchmarking, please visit www.apqc.org/pcf.
#
# Собрано tools/classifier_import.py pcf; не править руками – только новым импортом или заявкой (classifier/README.md).
axis: func
source: APQC PCF Cross-Industry 7.4
""", items)


# --- ISIC / ОКВЭД 2 ---------------------------------------------------------------------------------------------------

def sentence(s):
    s = s.strip()
    return s[:1].upper() + s[1:].lower() if s.isupper() else s


def isic(isic_path, okved_path):
    rows = list(csv.DictReader(open(isic_path, encoding="utf-8")))
    ok = {x["c"]: x["n"] for x in json.load(open(okved_path, encoding="utf-8")) if x["v"] in (0, 2)}
    items, sec = [], None
    for r in rows:
        c = r["Code"]
        if c.isalpha():
            sec = c
            items.append({"code": c, "en": r["Description"], "ru": sentence(ok[c])})
        elif len(c) == 2:
            items.append({"code": c, "parent": sec, "en": r["Description"], "ru": ok[c]})
    if len(items) != len(ok):
        sys.exit(f"isic: разделов и подразделов {len(items)}, в ОКВЭД 2 – {len(ok)}")
    emit("""# Ось «Отрасль» – разделы и подразделы ISIC Rev.4 (ООН); ru – те же разделы и подразделы ОКВЭД 2 (ОК 029-2014,
# КДЕС Ред. 2): коды совпадают один к одному. Код раздела – буква, подраздела – две цифры.
# Собрано tools/classifier_import.py isic; не править руками – только новым импортом или заявкой.
axis: ind
source: ISIC Rev.4 (UN Statistics Division); ОКВЭД 2 ОК 029-2014 (Росстат)
""", items)


# --- ISCO-08 / ОКЗ ----------------------------------------------------------------------------------------------------

# Группы МСКЗ-08, которых нет в ОКЗ под тем же кодом: перевод федерации и группы ОКЗ, куда они разнесены.
ISCO_ONLY = {
    "2120": ("Математики, актуарии и статистики", ["2121", "2122"]),
    "3315": ("Оценщики и эксперты по оценке ущерба", ["2414"]),
    "3435": ("Прочий средний персонал в области искусства и культуры", ["3439"]),
    "4414": ("Писцы и родственные занятия", None),
    "5161": ("Астрологи, гадалки и родственные занятия", None),
    "632": ("Животноводы, ведущие натуральное хозяйство", None),
    "6320": ("Животноводы, ведущие натуральное хозяйство", None),
    "633": ("Растениеводы и животноводы, ведущие натуральное хозяйство", None),
    "6330": ("Растениеводы и животноводы, ведущие натуральное хозяйство", None),
    "634": ("Рыбаки, охотники, звероловы и собиратели, ведущие натуральное хозяйство", None),
    "6340": ("Рыбаки, охотники, звероловы и собиратели, ведущие натуральное хозяйство", None),
}


def isco(isco_path, okz_path):
    import openpyxl
    ws = openpyxl.load_workbook(isco_path, read_only=True).worksheets[0]
    rows = [r for r in list(ws.iter_rows(values_only=True))[1:] if r and r[1] is not None]
    oz = openpyxl.load_workbook(okz_path, read_only=True).worksheets[0]
    okz = {}
    for r in oz.iter_rows(values_only=True):
        if r and r[1] is not None and re.fullmatch(r"\d{1,4}", str(r[1])):
            okz[str(r[1])] = r[3]
    items = []
    for r in rows:
        c, en = str(r[1]), r[2].strip()
        it = {"code": c, "parent": c[:-1] or None, "en": en}
        if c in okz:
            it["ru"] = okz[c]
        elif c in ISCO_ONLY:
            it["ru"], it["okz"] = ISCO_ONLY[c]
        else:
            sys.exit(f"isco: у {c} нет группы ОКЗ и перевода")
        items.append(it)
    emit("""# Ось «Роль человека» – группы занятий МСКЗ-08 (ISCO-08, МОТ); ru – ОКЗ ОК 010-2014 (МСКЗ-08) с изменением 1/2021,
# коды те же. Где ОКЗ разошёлся с МСКЗ – перевод федерации и группы ОКЗ в okz.
# Собрано tools/classifier_import.py isco; не править руками – только новым импортом или заявкой.
axis: role
source: ISCO-08 (ILO); ОКЗ ОК 010-2014 (Росстандарт)
""", items)


# --- IPTC Media Topics -----------------------------------------------------------------------------------------------

def iptc(src_path, ru_path):
    src = json.load(open(src_path, encoding="utf-8"))
    if ru_path.endswith(".yaml"):  # перевод из текущей оси: новый импорт сохраняет прежние названия
        import yaml
        ru = {it["code"]: it["ru"] for it in yaml.safe_load(open(ru_path, encoding="utf-8"))["items"]}
    else:
        ru = json.load(open(ru_path, encoding="utf-8"))
    missing = [c["qcode"] for c in src["conceptSet"] if not c.get("retired") and c["qcode"].split(":", 1)[1] not in ru]
    if missing:
        sys.exit(f"нет перевода для {len(missing)} тем, например {missing[:5]} – добавьте в ru.json")
    concepts = [c for c in src["conceptSet"] if not c.get("retired")]
    items = []
    for c in concepts:
        code = c["qcode"].split(":", 1)[1]
        en = c["prefLabel"].get("en-GB") or c["prefLabel"]["en-US"]
        parent = [b.rsplit("/", 1)[1] for b in c.get("broader", [])]
        items.append({"code": code, "parent": parent[0] if len(parent) == 1 else (parent or None),
                      "en": en[:1].upper() + en[1:], "ru": ru[code]})
    items.sort(key=lambda it: (it["code"]))
    emit(f"""# Ось «Тема» – IPTC Media Topics (выпуск {src.get("dateReleased", "")[:10]}), без снятых тем; ru – перевод федерации.
# Код – восьмизначный номер темы IPTC. Собрано tools/classifier_import.py iptc; не править руками – только новым
# импортом или заявкой. Лицензия источника – CC BY 4.0, атрибуция – classifier/README.md.
axis: topic
source: IPTC Media Topics (IPTC, CC BY 4.0), перевод федерации
""", items)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"pcf": pcf, "isic": isic, "isco": isco, "iptc": iptc}[cmd](*args)
