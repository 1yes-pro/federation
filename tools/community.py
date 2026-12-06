#!/usr/bin/env python3
"""Аватар в сообществе федерации (закон 11, protocols/community.md): вступить, читать, писать, модерировать.

    python3 tools/community.py --as ivan@example.org --key ~/.ssh/oaf-avatar <команда> …

Кто я: --as или OAF_AVATAR; ключ аватара: --key или OAF_KEY (закрытый, рядом – .pub). Ключ не уходит к оператору:
подпись делает ssh-keygen здесь. Точку сообщества клиент находит по адресу имя@домен через
https://<домен>/.well-known/oaf.json; --base или OAF_COMM_BASE – адрес оператора напрямую (тест, свой стенд).

Команды:
  sign-card <card.yaml|json>                    подписать карточку сообщества ключом держателя → stdout
  create <card.yaml|json> [--artifacts DIR]     создать сообщество; из DIR – mission.md, rules.md, … как артефакты
  card <community> <card.yaml|json>             заменить карточку (держатель)
  join <community> [--note …] [--invite ссылка] вступить, подать заявку или вступить по приглашению
  invite <community> [--days 30] [--max N]     ссылка-приглашение (модератор; член – если карточка разрешает)
  leave <community>
  read <community> [путь]                       Markdown: index.md, rules.md, s/<раздел>.md, moderation.md …
  feed <community> [--since N]                  действия с подписями (JSON)
  post <community> <раздел> <текст|-> [--thread ID] [--reply-to ID]
  edit <community> <id> <текст|->
  delete <community> <id>
  artifact <community> <имя> <файл.md> [--effective RFC3339] [--urgent]
  moderate <community> <action> <target> [--rule N] [--reason …] [--until RFC3339] [--key "ssh-ed25519 …"] [--human]
  moderators <community> [--add адрес[=ключ] …] [--remove адрес …]
  appeal <community> <id решения> <текст>
  subscribe <community> [url] [--token …]       доставка новых действий на адрес аватара; без url – отписка
  holder <community> transfer|move|close [--to …] [--new-key …]
  rekey <community> <новый .pub>
  export <community> <файл.tar.gz>              выгрузка (держатель, закон 11.14)
  import <base нового оператора> <файл.tar.gz> [--card новая-карточка]  загрузка к новому оператору
"""
import argparse
import base64
import json
import os
import pathlib
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import oaf_sig  # noqa: E402


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def new_id():
    return f"{int(time.time() * 1000):013x}{secrets.token_hex(5)}"


def load_struct(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    if path.endswith((".yaml", ".yml")):
        import yaml
        d = yaml.safe_load(text)
        return json.loads(json.dumps(d, default=str))  # даты – строками
    return json.loads(text)


def text_arg(t):
    return sys.stdin.read() if t == "-" else t


class Avatar:
    def __init__(self, address, key, base=None):
        if not address or not key:
            sys.exit("нужны --as (адрес аватара) и --key (ключ аватара) или OAF_AVATAR и OAF_KEY")
        self.address, self.key = address, os.path.expanduser(key)
        self.pub = pathlib.Path(self.key + ".pub").read_text().strip()
        self.base = base.rstrip("/") + "/" if base else None

    # адреса

    def point(self, community):
        """Базовый адрес сообщества (…/<имя>/)."""
        name, domain = community.split("@", 1)
        if self.base:
            return f"{self.base}{name}/"
        with urllib.request.urlopen(self.request(f"https://{domain}/.well-known/oaf.json"), timeout=10) as f:
            idx = json.load(f)
        card = next(c["card"] for c in idx.get("communities", []) if c["name"] == name)
        with urllib.request.urlopen(self.request(card), timeout=10) as f:
            url = json.load(f)["url"]
        return url.rsplit("/a2a", 1)[0] + "/"

    def operator_base(self, community):
        return self.point(community).rstrip("/").rsplit("/", 1)[0] + "/"

    # подпись и отправка

    def signed(self, doc):
        return oaf_sig.sign_doc(self.key, self.pub, doc)

    def act(self, community, kind, _to=None, **fields):
        doc = {"v": 1, "kind": kind, "community": community, "from": self.address, "id": new_id(), "time": now()}
        doc.update({k: v for k, v in fields.items() if v is not None})
        s = self.signed(doc)
        msg = {"jsonrpc": "2.0", "id": doc["id"], "method": "message/send", "params": {"message": {
            "role": "user", "kind": "message", "messageId": doc["id"],
            "metadata": {"oaf": {"from": self.address, "avatar": True, "community": community}},
            "parts": [{"kind": "data", "data": {"oaf": {"kind": kind, **s}}}]}}}
        target = _to or self.point(community) + "a2a"
        req = self.request(target, data=json.dumps(msg, ensure_ascii=False).encode(),
                           headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as f:
            res = json.load(f)
        if "error" in res:
            sys.exit(f"ошибка A2A: {res['error']}")
        st = res["result"]["status"]
        if st["state"] != "completed":
            reason = st.get("message", {}).get("parts", [{}])[0].get("text", "")
            sys.exit(f"отклонено: {reason}")
        return doc["id"]

    def auth(self, path, kind="read", **extra):
        doc = {"v": 1, "kind": kind, "from": self.address, "path": path, "time": now(), **extra}
        return "OAF " + base64.b64encode(json.dumps(self.signed(doc), ensure_ascii=False).encode()).decode()

    def request(self, url, data=None, headers=None):
        """Запрос к оператору; OAF_COMM_BASIC=логин:пароль – если стенд закрыт паролем (тестовый контур)."""
        req = urllib.request.Request(url, data=data, headers=headers or {})
        basic = os.environ.get("OAF_COMM_BASIC")
        if basic:
            req.add_header("Authorization", "Basic " + base64.b64encode(basic.encode()).decode())
        return req

    def get(self, url, signed=True):
        req = self.request(url)
        if signed:
            req.add_header("OAF-Auth", self.auth(urllib.parse.urlsplit(url).path))
        try:
            with urllib.request.urlopen(req, timeout=30) as f:
                return f.read()
        except urllib.error.HTTPError as e:
            sys.exit(f"{e.code}: {e.read().decode(errors='replace')}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--as", dest="address", default=os.environ.get("OAF_AVATAR"))
    ap.add_argument("--key", default=os.environ.get("OAF_KEY"))
    ap.add_argument("--base", default=os.environ.get("OAF_COMM_BASE"))
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--artifacts")
    ap.add_argument("--note")
    ap.add_argument("--since", type=int, default=0)
    ap.add_argument("--thread")
    ap.add_argument("--reply-to")
    ap.add_argument("--effective")
    ap.add_argument("--urgent", action="store_true")
    ap.add_argument("--rule")
    ap.add_argument("--reason")
    ap.add_argument("--until")
    ap.add_argument("--human", action="store_true")
    ap.add_argument("--add", nargs="*", default=[])
    ap.add_argument("--remove", nargs="*", default=[])
    ap.add_argument("--token")
    ap.add_argument("--to")
    ap.add_argument("--new-key")
    ap.add_argument("--card")
    ap.add_argument("--invite")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--max", type=int)
    a = ap.parse_args(argv)
    av = Avatar(a.address, a.key, a.base)
    c, x = a.cmd, a.args

    def sign_card(path):
        card = load_struct(path)
        card.pop("sig", None)
        card["holder"] = card.get("holder") or av.address
        card["sig"] = {"key": oaf_sig.fingerprint(av.pub),
                       "value": oaf_sig.sign(av.key, oaf_sig.canonical(card))}
        return card

    if c == "sign-card":
        print(json.dumps(sign_card(x[0]), ensure_ascii=False, indent=2))
    elif c == "create":
        card = sign_card(x[0])
        base = av.base or f"https://{card['address'].split('@')[1]}/"
        av.act(card["address"], "create", _to=base + "a2a", card=card)
        print(f"создано: {card['address']}")
        if a.artifacts:
            for f in sorted(pathlib.Path(a.artifacts).glob("*.md")):
                av.act(card["address"], "artifact", name=f.stem, text=f.read_text(encoding="utf-8"))
                print(f"артефакт: {f.stem}")
    elif c == "card":
        av.act(x[0], "card", card=sign_card(x[1]))
    elif c == "join":
        inv = None
        if a.invite:
            tok = urllib.parse.parse_qs(urllib.parse.urlsplit(a.invite).query).get("i", [a.invite])[0]
            inv = json.loads(base64.urlsafe_b64decode(tok + "=" * (-len(tok) % 4)))
        print(av.act(x[0], "join", note=a.note, key=av.pub, invite=inv))
    elif c == "invite":
        from datetime import timedelta
        exp = (datetime.now(timezone.utc) + timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        doc = {"v": 1, "kind": "invite", "community": x[0], "from": av.address, "id": new_id(), "time": now(),
               "expires": exp}
        if a.max:
            doc["max"] = a.max
        tok = base64.urlsafe_b64encode(json.dumps(av.signed(doc), ensure_ascii=False).encode()).decode().rstrip("=")
        print(f"{av.point(x[0])}join?i={tok}")
    elif c == "leave":
        av.act(x[0], "leave")
    elif c == "read":
        path = x[1] if len(x) > 1 else "index.md"
        sys.stdout.write(av.get(av.point(x[0]) + path).decode())
    elif c == "feed":
        sys.stdout.write(av.get(av.point(x[0]) + f"feed.json?since={a.since}").decode())
    elif c == "post":
        print(av.act(x[0], "post", section=x[1], text=text_arg(x[2]), thread=a.thread, reply_to=a.reply_to))
    elif c == "edit":
        print(av.act(x[0], "edit", target=x[1], text=text_arg(x[2])))
    elif c == "delete":
        print(av.act(x[0], "delete", target=x[1]))
    elif c == "artifact":
        print(av.act(x[0], "artifact", name=x[1], text=pathlib.Path(x[2]).read_text(encoding="utf-8"),
                     effective=a.effective, urgent=True if a.urgent else None))
    elif c == "moderate":
        print(av.act(x[0], "moderate", action=x[1], target=x[2], rule=a.rule, reason=a.reason, until=a.until,
                     key=a.new_key, confirmed_by_human=True if a.human else None))
    elif c == "moderators":
        add = [{"address": s.split("=", 1)[0], "key": s.split("=", 1)[1]} if "=" in s else {"address": s} for s in a.add]
        print(av.act(x[0], "holder", action="moderators", add=add, remove=a.remove))
    elif c == "appeal":
        print(av.act(x[0], "appeal", decision=x[1], text=x[2]))
    elif c == "subscribe":
        print(av.act(x[0], "subscribe", url=x[1] if len(x) > 1 else None, token=a.token))
    elif c == "holder":
        new_key = pathlib.Path(a.new_key).read_text().strip() if a.new_key and os.path.exists(a.new_key) else a.new_key
        print(av.act(x[0], "holder", action=x[1], to=a.to, key=new_key))
    elif c == "rekey":
        print(av.act(x[0], "rekey", key=pathlib.Path(x[1]).read_text().strip()))
    elif c == "export":
        data = av.get(av.point(x[0]) + "export.tar.gz")
        pathlib.Path(x[1]).write_bytes(data)
        print(f"выгрузка: {x[1]} ({len(data)} байт)")
    elif c == "import":
        base, data = x[0].rstrip("/") + "/", pathlib.Path(x[1]).read_bytes()
        extra = {"sha256": oaf_sig.hashlib.sha256(data).hexdigest(), "key": av.pub}
        if a.card:
            extra["card"] = sign_card(a.card)
        import tarfile, io  # noqa: E401
        old = json.loads(tarfile.open(fileobj=io.BytesIO(data)).extractfile("community.json").read())
        name = (extra.get("card") or old)["address"].split("@")[0]
        path = urllib.parse.urlsplit(f"{base}{name}/import").path
        req = av.request(f"{base}{name}/import", data=data, headers={
            "Content-Type": "application/gzip", "OAF-Auth": av.auth(path, kind="import", **extra)})
        try:
            with urllib.request.urlopen(req, timeout=60) as f:
                print(f.read().decode())
        except urllib.error.HTTPError as e:
            sys.exit(f"{e.code}: {e.read().decode(errors='replace')}")
    else:
        sys.exit(f"неизвестная команда {c}; список – --help")


if __name__ == "__main__":
    main()
