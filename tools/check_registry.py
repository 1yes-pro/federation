#!/usr/bin/env python3
"""Проверка реестра по протоколам (закон 3.2, protocols/).

    python3 tools/check_registry.py                       # файлы реестра
    python3 tools/check_registry.py --commits BASE..HEAD  # и подписи коммитов заявки
    python3 tools/check_registry.py --history             # и вся история main от стартовой записи (закон 3.8)
    python3 tools/check_registry.py --auto-edition BASE..HEAD [--fetch]
                                  # заявка – только смена редакции оферты: слить без решения оператора (закон 3.6)

Нужны pyyaml и jsonschema. Подписи – ssh-keygen и git с поддержкой подписи по ключу SSH.
"""
import argparse
import base64
import math
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = pathlib.Path(__file__).resolve().parent.parent
REG = ROOT / "registry"
PROT = ROOT / "protocols"
CLS = ROOT / "classifier"
AXES = ("func", "work", "sys", "role", "ind", "topic")
sys.path.insert(0, str(ROOT / "tools"))
from edition import edition  # noqa: E402

errors = []


class Loader(yaml.SafeLoader):
    """Даты остаются строками: так их и проверяет JSON Schema."""


Loader.yaml_implicit_resolvers = {k: [r for r in v if r[0] != "tag:yaml.org,2002:timestamp"]
                                  for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}


def err(path, msg):
    errors.append(f"{path.relative_to(ROOT) if isinstance(path, pathlib.Path) else path}: {msg}")


def schema(name):
    return Draft202012Validator(json.loads((PROT / name).read_text()), format_checker=FormatChecker())


def load(path):
    try:
        return yaml.load(path.read_text(), Loader=Loader)
    except yaml.YAMLError as e:
        err(path, f"YAML: {e}")
        return None


def validate(v, doc, path):
    for e in sorted(v.iter_errors(doc), key=lambda e: list(e.path)):
        err(path, f"{'/'.join(map(str, e.path)) or '<корень>'}: {e.message}")


GENESIS = "registry/genesis.yaml"


def is_record(path):
    """Файл записи реестра; README и прочее оформление – не записи."""
    return path == GENESIS or path.startswith(("registry/participants/", "registry/units/", "registry/clouds/",
                                                    "registry/communities/"))


def fingerprint(sign):
    """Отпечаток ключа SSH, как у ssh-keygen -l: SHA256:<base64 без =>."""
    blob = base64.b64decode(sign.split()[1])
    return "SHA256:" + base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True).stdout


def at(rev, path):
    """YAML файла в ревизии; нет файла – {}."""
    out = subprocess.run(["git", "-C", ROOT, "show", f"{rev}:{path}"], capture_output=True, text=True)
    return (yaml.load(out.stdout, Loader=Loader) or {}) if out.returncode == 0 else {}


def signer(commit, allowed):
    """Кто подписал коммит из списка allowed [(имя, ключ)]; None – подписи нет или ключ не из списка."""
    with tempfile.NamedTemporaryFile("w", suffix=".allowed") as af:
        for who, key in allowed:
            af.write(f'{who} namespaces="git" {key}\n')
        af.flush()
        r = subprocess.run(["git", "-C", ROOT, "-c", "gpg.format=ssh", "-c", f"gpg.ssh.allowedSignersFile={af.name}",
                            "verify-commit", "--raw", commit], capture_output=True, text=True)
    m = re.search(r'Good "git" signature for (\S+)', r.stderr)
    return m.group(1) if m else None


def seconds(d):
    """'15s', '100ms', '2m' -> секунды."""
    m = re.fullmatch(r"([0-9]+)(ms|s|m|h)", d or "")
    return int(m.group(1)) * {"ms": 0.001, "s": 1, "m": 60, "h": 3600}[m.group(2)] if m else None


def minute_price(cloud, xf):
    """Цена минуты класса или бессерверной конфигурации (protocols/compute.md); None – класса нет."""
    if xf.get("class") == "serverless":
        s = cloud.get("serverless")
        if not s:
            return None
        return round(xf.get("cores", 0) * float(s["core_minute"]) + xf.get("ram_gb", 0) * float(s["gb_minute"]), 4)
    for c in cloud.get("classes", []):
        if c.get("class") == xf.get("class"):
            return float(c["minute"])
    return None


def check_xfed(cf, where, xf, cloud_id, cloud):
    """Класс, ядра, память и шаг операции против цен облака; возвращает (цена минуты, шаг, с) или None."""
    price = minute_price(cloud, xf)
    if price is None:
        err(cf, f"{where}: класса {xf.get('class')!r} нет в registry/clouds/{cloud_id}/cloud.yaml")
        return None
    if xf.get("class") != "serverless" and ("cores" in xf or "ram_gb" in xf):
        err(cf, f"{where}: у класса {xf.get('class')} ядра и память задаёт облако – cores и ram_gb только у serverless")
    if xf.get("class") == "serverless":
        s = cloud["serverless"]
        cores, ram = xf.get("cores", 0), xf.get("ram_gb", 0)
        if not s["cores"]["min"] <= cores <= s["cores"]["max"]:
            err(cf, f"{where}: ядра {cores} вне пределов облака {s['cores']['min']}–{s['cores']['max']}")
        r = s["ram_gb_per_core"]
        if cores and not r["min"] <= ram / cores <= r["max"] + 1e-9:
            err(cf, f"{where}: память на ядро {ram / cores:g} ГБ вне пределов облака {r['min']}–{r['max']}")
    cstep, step = seconds(cloud.get("step")), seconds(xf.get("step") or cloud.get("step"))
    if cstep and step and (step < cstep or abs(step / cstep - round(step / cstep)) > 1e-9):
        err(cf, f"{where}: шаг {xf.get('step')} не кратен шагу облака {cloud.get('step')}")
    return price, step


def known_editions():
    f = ROOT / "editions.yaml"
    eds = {e["edition"] for e in (yaml.safe_load(f.read_text()) or {}).get("editions", [])} if f.exists() else set()
    return eds | {edition()}


def parents(it):
    p = it.get("parent")
    return [] if p is None else p if isinstance(p, list) else [p]


def check_classifier():
    """Оси классификатора (classifier/README.md): схема, коды без повторов, родители есть, дерево без циклов."""
    v = schema("classifier.schema.json")
    axes = {}
    for a in AXES:
        f = CLS / f"{a}.yaml"
        if not f.exists():
            err(f, "нет файла оси")
            continue
        d = load(f) or {}
        validate(v, d, f)
        if d.get("axis") != a:
            err(f, f"axis {d.get('axis')!r} не совпадает с именем файла")
        codes = {}
        for it in d.get("items", []):
            if it.get("code") in codes:
                err(f, f"код {it.get('code')!r} повторяется")
            codes[it.get("code")] = it
        for c, it in codes.items():
            for p in parents(it):
                if p not in codes:
                    err(f, f"{c}: нет родителя {p!r}")
            seen, todo = set(), parents(it)
            while todo:
                p = todo.pop()
                if p == c:
                    err(f, f"{c}: цикл в дереве")
                    break
                if p in seen or p not in codes:
                    continue
                seen.add(p)
                todo += parents(codes[p])
        axes[a] = codes
    return axes


def ancestors(codes, c):
    out, todo = set(), parents(codes.get(c, {}))
    while todo:
        p = todo.pop()
        if p not in out:
            out.add(p)
            todo += parents(codes.get(p, {}))
    return out


def check_classes(f, classes, axes):
    for a, got in (classes or {}).items():
        codes = axes.get(a, {})
        for c in got:
            if c not in codes:
                err(f, f"classes.{a}: кода {c!r} нет в classifier/{a}.yaml")
            elif ancestors(codes, c) & set(got):
                err(f, f"classes.{a}: {c!r} уже покрыт своим предком из списка – оставьте один")


STD_LICENSES = {"MIT", "Apache-2.0", "MPL-2.0", "GPL-3.0-only", "GPL-3.0-or-later", "AGPL-3.0-only",
                "AGPL-3.0-or-later", "BUSL-1.1"}
RIDER = "LicenseRef-OAF-AC-1.0"
PROPRIETARY = "LicenseRef-OAF-Proprietary-1.0"


def check_license(f, lic):
    """Закон 9: у единицы – стандартная лицензия федерации (licenses/) или собственная с адресом текста."""
    unit = (lic or {}).get("unit", "")
    parts = [x.strip() for x in unit.split(" AND ")]
    base, extra = parts[0], parts[1:]
    if base == PROPRIETARY:
        if extra:
            err(f, "license.unit: к закрытой лицензии федерации дополнение не ставится – запреты обхода в её тексте")
    elif base in STD_LICENSES:
        if extra not in ([], [RIDER]):
            err(f, f"license.unit: после {base} допускается только «AND {RIDER}»")
    elif base.startswith("LicenseRef-") and not extra:
        if not lic.get("url"):
            err(f, "license.unit: собственная лицензия – нужен license.url с текстом (пункт 9.1)")
    else:
        err(f, f"license.unit {unit!r}: стандартная лицензия федерации (licenses/README.md) или LicenseRef-<автор>-<имя>")
    if base == "BUSL-1.1" and not lic.get("change"):
        err(f, "license.change: у BUSL-1.1 – дата и лицензия перехода")
    for i, b in enumerate(lic.get("behind") or []):
        if "LicenseRef-" in b.get("license", "") and RIDER not in b["license"] and PROPRIETARY not in b["license"] \
                and not b.get("url"):
            err(f, f"license.behind[{i}]: лицензия {b['license']!r} – нужен url с текстом")
        if b.get("license", "").startswith("BUSL-1.1") and not b.get("change"):
            err(f, f"license.behind[{i}]: у BUSL-1.1 – change")


def check_files():
    part_v, card_v = schema("participant.schema.json"), schema("unit-card.schema.json")
    axes = check_classifier()
    eds = known_editions()
    participants = {}
    for f in sorted((REG / "participants").glob("*.yaml")):
        d = load(f)
        if d is None:
            continue
        validate(part_v, d, f)
        if d.get("id") != f.stem:
            err(f, f"id {d.get('id')!r} не совпадает с именем файла")
        if d.get("offer", {}).get("edition") not in eds:
            err(f, "offer.edition – неизвестная редакция (tools/edition.py, editions.yaml)")
        participants[f.stem] = d

    gf = ROOT / GENESIS
    if gf.exists():
        g = load(gf) or {}
        if set(g) != {"v", "operator", "key", "edition", "since"} or g.get("v") != 1:
            err(gf, "поля стартовой записи: v: 1, operator, key, edition, since")
        op = participants.get(g.get("operator"))
        if not op:
            err(gf, f"оператор {g.get('operator')!r} не записан в registry/participants/")
        else:
            if "registry-operator" not in op.get("roles", []):
                err(gf, "у оператора нет роли registry-operator")
            if g.get("key") not in {fingerprint(k["sign"]) for k in op.get("keys", [])}:
                err(gf, "отпечаток key не совпадает ни с одним ключом оператора")
        if g.get("edition") not in eds:
            err(gf, "edition – неизвестная редакция")
    elif participants:
        err(GENESIS, "в реестре есть записи, а стартовой записи нет (закон 3.8)")

    clouds_v = schema("cloud.schema.json")
    clouds = {}
    for f in sorted((REG / "clouds").glob("*/cloud.yaml")):
        d = load(f) or {}
        validate(clouds_v, d, f)
        if d.get("cloud") != f.parent.name:
            err(f, f"cloud {d.get('cloud')!r} не совпадает с каталогом")
        s = d.get("serverless") or {}
        for k in ("cores", "ram_gb_per_core"):
            if k in s and s[k].get("min", 0) > s[k].get("max", 0):
                err(f, f"serverless.{k}: min больше max")
        clouds[f.parent.name] = d
        if f.parent.name not in participants or "cloud" not in participants[f.parent.name].get("roles", []):
            err(f, "облако не зарегистрировано участником с ролью cloud")

    ops_v = schema("community-operator.schema.json")
    for f in sorted((REG / "communities").glob("*/operator.yaml")):
        d = load(f) or {}
        validate(ops_v, d, f)
        if d.get("operator") != f.parent.name:
            err(f, f"operator {d.get('operator')!r} не совпадает с каталогом")
        if f.parent.name not in participants or "community-operator" not in participants[f.parent.name].get("roles", []):
            err(f, "оператор сообществ не зарегистрирован участником с ролью community-operator")

    for f in sorted((REG / "units").glob("*/*/card.yaml")):
        d = load(f)
        if d is None:
            continue
        validate(card_v, d, f)
        author, unit = f.parent.parent.name, f.parent.name
        if d.get("id") != f"{author}/{unit}":
            err(f, f"id {d.get('id')!r} не совпадает с путём {author}/{unit}")
        if d.get("author") != author:
            err(f, "author не совпадает с каталогом")
        if author not in participants:
            err(f, f"автор {author} не зарегистрирован (сначала заявка «Участник»)")
        check_classes(f, d.get("classes"), axes)
        check_license(f, d.get("license"))
        ops, costs = {}, {}
        clouds_of_unit = [x.split(":", 1)[1] for x in d.get("distribution", {}).get("execution", [])
                          if x.startswith("cloud:") and x != "cloud:any"]
        for xf in d.get("ops", []):
            name = xf.get("op")
            if name in ops:
                err(f, f"ops: операция {name!r} повторяется")
            ops[name] = xf
            where = f"ops {name}"
            for cl in clouds_of_unit:
                if cl not in clouds:
                    err(f, f"{where}: облако {cl} не объявлено (registry/clouds/{cl}/cloud.yaml)")
                    continue
                got = check_xfed(f, where, xf, cl, clouds[cl])
                if got:
                    costs[name] = (*got, seconds(xf.get("timeout")), xf.get("unit"))
        for u in d.get("price", {}).get("units", []):
            op = u.get("op")
            if op and op not in ops:
                err(f, f"price: операции {op!r} нет в ops карточки")
            if u.get("cloud") and u.get("license"):
                if abs(float(u["cloud"]) + float(u["license"]) - float(u["retail"])) > 0.00005:
                    err(f, f"price {op}: cloud + license ≠ retail")
            if op in costs and u.get("cloud"):
                minute, step, timeout, _ = costs[op]
                share = float(u["cloud"])
                if u.get("unit") == "minute" and abs(share - minute) > 0.00005:
                    err(f, f"price {op}: доля облака за минуту {u['cloud']} ≠ цене минуты облака {minute:.4f}")
                if u.get("unit") == "run" and timeout and step:
                    worst = math.ceil(timeout / step) * step / 60 * minute
                    if share + 0.005 < worst:
                        err(f, f"price {op}: доля облака за запуск {u['cloud']} меньше цены облака за timeout "
                               f"({worst:.2f}, protocols/compute.md)")
    return participants


def check_commits(rng):
    """Каждый коммит заявки подписан ключом участника, чей каталог он меняет, или оператора реестра."""
    base, head = rng.split("..")
    head = head or "HEAD"
    signers = {}
    for side in (base, head):
        out = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "--name-only", side, "registry/participants"],
                             capture_output=True, text=True).stdout.split()
        for path in out:
            if not (path.endswith(".yaml") and path.count("/") == 2):
                continue  # только записи участников: отчёты проверки (participants/checks/) – не записи
            pid = pathlib.Path(path).stem
            if side == head and pid in signers:
                continue  # смена ключа – по прежнему ключу
            doc = yaml.load(subprocess.run(["git", "-C", ROOT, "show", f"{side}:{path}"],
                                                capture_output=True, text=True).stdout, Loader=Loader) or {}
            signers[pid] = (doc.get("keys") or [], doc.get("roles") or [])
    with tempfile.NamedTemporaryFile("w", suffix=".allowed", delete=False) as af:
        for pid, (keys, _) in signers.items():
            for k in keys:
                if k.get("use") != "edition":  # ключ смены редакции подписывает только слияние (закон 3.6)
                    af.write(f'{pid} namespaces="git" {k["sign"]}\n')
    operators = {p for p, (_, roles) in signers.items() if "registry-operator" in roles}
    commits = subprocess.run(["git", "-C", ROOT, "rev-list", "--no-merges", rng],
                             capture_output=True, text=True).stdout.split()
    for c in commits:
        touched = subprocess.run(["git", "-C", ROOT, "diff-tree", "--no-commit-id", "--name-only", "-r", c],
                                 capture_output=True, text=True).stdout.split()
        if not any(is_record(t) for t in touched):
            continue  # правка законов, норм и оформления – по статье 59, подпись реестра не нужна
        if GENESIS in touched:
            err(f"коммит {c[:7]}", "стартовая запись не меняется заявкой (закон 3.8)")
        r = subprocess.run(["git", "-C", ROOT, "-c", "gpg.format=ssh", "-c", f"gpg.ssh.allowedSignersFile={af.name}",
                            "verify-commit", "--raw", c], capture_output=True, text=True)
        m = re.search(r'Good "git" signature for (\S+)', r.stderr)
        if not m:
            err(f"коммит {c[:7]}", "нет подписи ключом из реестра")
            continue
        who = m.group(1)
        for t in touched:
            parts = pathlib.Path(t).parts
            owner = None
            if parts[:2] == ("registry", "participants"):
                owner = pathlib.Path(t).stem
            elif parts[:2] in {("registry", "units"), ("registry", "clouds")} and len(parts) > 2:
                owner = parts[2]
            if parts[-2:-1] == ("checks",):
                owner = None if who in operators else "<оператор реестра>"
            if owner and owner != who and who not in operators:
                err(f"коммит {c[:7]}", f"{t}: подписан {who}, а запись принадлежит {owner}")


def edition_only(base, head):
    """Закон 3.6: между base и head изменён только offer.edition в записях участников, и новая редакция известна.
    Возвращает (участники, None) или (None, причина)."""
    touched = git("diff", "--name-only", base, head).split()
    if not touched:
        return None, "нет изменений"
    known = {e["edition"] for e in (at(head, "editions.yaml").get("editions") or [])}
    pids = []
    for t in touched:
        if not (t.startswith("registry/participants/") and t.endswith(".yaml")):
            return None, f"{t}: заявка меняет не только запись участника"
        old, new = at(base, t), at(head, t)
        if not old:
            return None, f"{t}: новая запись – это вступление, нужно решение оператора"
        oe, ne = (old.get("offer") or {}).get("edition"), (new.get("offer") or {}).get("edition")
        strip = lambda d: {**d, "offer": {k: v for k, v in (d.get("offer") or {}).items() if k != "edition"}}
        if strip(old) != strip(new) or oe == ne:
            return None, f"{t}: изменено не только offer.edition"
        if ne not in known:
            return None, f"{t}: редакции {ne} нет в editions.yaml"
        pids.append((pathlib.Path(t).stem, new["offer"].get("url"), ne))
    return pids, None


def offer_cites(url, ed):
    """Оферта по адресу ссылается на отпечаток редакции."""
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"Accept": "text/markdown, text/html"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return ed in r.read().decode("utf-8", "replace")
    except Exception:
        return False


def check_auto_edition(rng, fetch):
    """Заявка смены редакции: подписи участника, только offer.edition, оферта ссылается на редакцию."""
    base, head = rng.split("..")
    pids, why = edition_only(base, head or "HEAD")
    if why:
        err("заявка", f"не смена редакции: {why}")
        return
    check_commits(rng)
    for pid, url, ed in pids if fetch else []:
        if not offer_cites(url, ed):
            err(f"registry/participants/{pid}.yaml", f"оферта {url} не ссылается на {ed}")


def touched_first_parent(c):
    parents = git("rev-list", "--parents", "-n1", c).split()[1:]
    if not parents:
        return git("ls-tree", "-r", "--name-only", c).split()
    return git("diff", "--name-only", parents[0], c).split()


def check_history(rev="HEAD"):
    """Закон 3.8: реестр начинается стартовой записью, подписанной ключом из неё; дальше каждый коммит main,
    меняющий записи, подписан ключом оператора."""
    added = git("log", "--reverse", "--format=%H", "--diff-filter=A", rev, "--", GENESIS).split()
    if not added:
        err(GENESIS, "в истории нет стартовой записи")
        return
    first = added[0]
    g = at(first, GENESIS)
    op = g.get("operator")
    gkeys = [k["sign"] for k in at(first, f"registry/participants/{op}.yaml").get("keys", [])
             if fingerprint(k["sign"]) == g.get("key")]
    if signer(first, [(op, k) for k in gkeys]) != op:
        err(f"коммит {first[:7]}", f"стартовая запись не подписана ключом {g.get('key')}")
    seen = False
    for c in git("rev-list", "--first-parent", "--reverse", rev).split():
        if c == first:
            seen = True
            continue
        touched = [t for t in touched_first_parent(c) if is_record(t)]
        if not touched:
            continue
        if not seen:
            err(f"коммит {c[:7]}", "записи реестра до стартовой записи")
            continue
        if GENESIS in touched:
            err(f"коммит {c[:7]}", "стартовая запись изменена")
        ks = [k for side in (f"{c}^1", c) for k in at(side, f"registry/participants/{op}.yaml").get("keys", [])]
        if signer(c, [(op, k["sign"]) for k in ks if k.get("use") != "edition"]) == op:
            continue
        if signer(c, [(op, k["sign"]) for k in ks if k.get("use") == "edition"]) == op:
            _, why = edition_only(f"{c}^1", c)
            if why:
                err(f"коммит {c[:7]}", f"ключ смены редакции подписал не смену редакции: {why} (закон 3.6)")
            continue
        err(f"коммит {c[:7]}", "запись попала в main без подписи ключом оператора (закон 3.6, 3.8)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", help="диапазон коммитов заявки, BASE..HEAD")
    ap.add_argument("--history", action="store_true", help="история main от стартовой записи (закон 3.8)")
    ap.add_argument("--auto-edition", metavar="BASE..HEAD", help="заявка только меняет редакцию оферты (закон 3.6)")
    ap.add_argument("--fetch", action="store_true", help="с --auto-edition: проверить оферту по адресу")
    a = ap.parse_args()
    check_files()
    if a.commits:
        check_commits(a.commits)
    if a.history:
        check_history()
    if a.auto_edition:
        check_auto_edition(a.auto_edition, a.fetch)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("смена редакции – слить без решения оператора" if a.auto_edition else "реестр в порядке, редакция", edition())


if __name__ == "__main__":
    main()
