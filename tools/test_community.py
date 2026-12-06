#!/usr/bin/env python3
"""Сквозная проверка оператора сообществ и клиента аватара (закон 11, protocols/community.md).

    python3 tools/test_community.py

Поднимает двух операторов на свободных портах, создаёт ключи аватаров и проходит: создание, артефакты, правила с
отсрочкой, заявку и приглашение, сообщения и ветки, чужую и неверную подпись, модерацию и обжалование, закрытое
чтение, пределы, доставку, удаление, выгрузку и переезд. Нужен ssh-keygen (подпись на стороне аватара).
"""
import contextlib
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import community  # noqa: E402
import community_server as cs  # noqa: E402

DOMAIN = "communities.test.example"
DOMAIN2 = "other.test.example"


def keypair(d, name):
    p = pathlib.Path(d) / name
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", name, "-f", str(p)], check=True)
    return str(p), p.with_suffix(".pub").read_text().strip()


def operator(tmp, domain, bootstrap, free=None, classifier=None):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    port = srv.server_address[1]
    srv.server_close()
    env = {"OAF_COMM_DB": str(pathlib.Path(tmp) / f"{domain}.db"), "OAF_COMM_PORT": str(port),
           "OAF_COMM_DOMAIN": domain, "OAF_COMM_BASE": f"http://127.0.0.1:{port}/",
           "OAF_COMM_BOOTSTRAP": ";".join(f"{a}={k}" for a, k in bootstrap.items()),
           "OAF_COMM_FREE": json.dumps(free or {})}
    if classifier:
        env["OAF_COMM_CLASSIFIER"] = classifier
    cfg = cs.Config(env)
    store = cs.Store(cfg)
    op = cs.Operator(cfg, store)
    http = ThreadingHTTPServer((cfg.host, cfg.port), cs.make_handler(cfg, store, op, cs.Buckets(cfg.free["external_reads_per_min"])))
    threading.Thread(target=http.serve_forever, daemon=True).start()
    stop = threading.Event()
    threading.Thread(target=cs.deliver_loop, args=(cfg, store, stop), daemon=True).start()
    return cfg, store, http, stop


def run(*argv):
    """Клиент как из командной строки: (код, вывод)."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            community.main(list(argv))
        return 0, out.getvalue()
    except SystemExit as e:
        return 1, str(e.code)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with OPENER.open(req) as f:
            return f.status, f.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


class Inbox(BaseHTTPRequestHandler):
    got = []

    def do_POST(self):
        Inbox.got.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass


class CommunityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.k = {n: keypair(cls.tmp, n) for n in ("holder", "mod", "ivan", "olga", "stranger", "holder2")}
        cls.addr = {n: f"{n}@people.example" for n in cls.k}
        boot = {cls.addr[n]: cls.k[n][1] for n in ("holder", "mod", "olga")}
        cls.cls_file = str(pathlib.Path(cls.tmp) / "cls.json")
        pathlib.Path(cls.cls_file).write_text(json.dumps({"topic": ["13000000", "20000763"], "role": ["2511", "1330"]}))
        cls.cfg, cls.store, cls.http, cls.stop = operator(cls.tmp, DOMAIN, boot,
                                                          {"members": 4, "posts_per_day": 30, "external_reads_per_min": 1000},
                                                          cls.cls_file)
        cls.cfg2, cls.store2, cls.http2, cls.stop2 = operator(cls.tmp, DOMAIN2, {}, None)
        cls.base, cls.base2 = cls.cfg.base, cls.cfg2.base
        cls.com = f"ae@{DOMAIN}"
        card = {"v": 1, "address": cls.com, "name": "Agentic Enterprise", "holder": cls.addr["holder"],
                "operator": "1yes", "since": "2026-11-20", "language": ["ru"], "jurisdictions": ["RU"],
                "read": "open", "join": "request", "license": "CC-BY-4.0",
                "classes": {"topic": ["20000763"], "role": ["2511", "1330"]},
                "artifacts": {k: f"{cls.base}ae/{k}.md" for k in ("mission", "rules", "moderators")},
                "sections": ["general", "jobs"]}
        cls.card_file = str(pathlib.Path(cls.tmp) / "card.json")
        pathlib.Path(cls.card_file).write_text(json.dumps(card, ensure_ascii=False))
        art = pathlib.Path(cls.tmp) / "art"
        art.mkdir()
        (art / "mission.md").write_text("# Agentic Enterprise\n\nМетодология перехода к агентному предприятию.\n")
        (art / "rules.md").write_text("# Правила\n\n1. Без данных клиентов.\n2. Реклама – только в jobs.\n")
        cls.art = str(art)
        inbox = ThreadingHTTPServer(("127.0.0.1", 0), Inbox)
        threading.Thread(target=inbox.serve_forever, daemon=True).start()
        cls.inbox_url = f"http://127.0.0.1:{inbox.server_address[1]}/"

    def as_(self, who, *argv, base=None):
        return run("--as", self.addr[who], "--key", self.k[who][0], "--base", base or self.base, *argv)

    def test_all(self):
        # создание: неверные коды классификатора отклоняются, верные – проходят
        bad = json.loads(pathlib.Path(self.card_file).read_text())
        bad["classes"]["topic"] = ["99999999"]
        bad_file = pathlib.Path(self.tmp) / "bad.json"
        bad_file.write_text(json.dumps(bad))
        code, out = self.as_("holder", "create", str(bad_file))
        self.assertEqual(code, 1)
        self.assertIn("не найдены на оси topic", out)
        code, out = self.as_("stranger", "create", self.card_file)
        self.assertIn("ключ аватара неизвестен", out)
        code, out = self.as_("holder", "create", self.card_file, "--artifacts", self.art)
        self.assertEqual(code, 0, out)

        # чтение без ключа: Markdown, лицензия в первой строке, реестр и карточка A2A
        st, idx = get(self.base + "ae/index.md")
        self.assertEqual(st, 200)
        self.assertTrue(idx.startswith("> Лицензия содержания: CC-BY-4.0"))
        self.assertIn("Методология перехода", idx)
        st, reg = get(self.base + ".well-known/oaf-communities.json")
        self.assertEqual(json.loads(reg)["communities"][0]["address"], self.com)
        st, card = get(self.base + "ae/card.json")
        self.assertEqual(json.loads(card)["capabilities"]["extensions"][0]["params"]["of"], "community")

        # модераторы назначает держатель
        code, out = self.as_("holder", "moderators", self.com, "--add", self.addr["mod"])
        self.assertEqual(code, 0, out)
        self.assertIn(self.addr["mod"], get(self.base + "ae/moderators.md")[1])

        # правила: новая редакция – не раньше чем через 7 дней; срочная – сразу
        rules2 = pathlib.Path(self.tmp) / "rules2.md"
        rules2.write_text("# Правила\n\n1. Без данных клиентов.\n2. Реклама – только в jobs.\n3. Без ссылок первые сутки.\n")
        code, out = self.as_("mod", "artifact", self.com, "rules", str(rules2))
        self.assertIn("не раньше чем через 7 дней", out)
        eff = (datetime.now(timezone.utc) + timedelta(days=7, minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        code, out = self.as_("mod", "artifact", self.com, "rules", str(rules2), "--effective", eff)
        self.assertEqual(code, 0, out)
        st, rules = get(self.base + "ae/rules.md")
        self.assertNotIn("3. Без ссылок", rules)
        self.assertIn("Новая редакция вступит в силу", rules)

        # вступление: open-ключ olga известен, но вступление по заявке; ivan без карточки – заявка со своим ключом
        code, out = self.as_("olga", "join", self.com)
        self.assertEqual(code, 0, out)
        code, out = self.as_("olga", "post", self.com, "general", "Привет")
        self.assertIn("только член", out)
        code, out = self.as_("mod", "moderate", self.com, "admit", self.addr["olga"])
        self.assertEqual(code, 0, out)
        code, out = self.as_("ivan", "join", self.com)
        self.assertEqual(code, 0, out)
        code, out = self.as_("mod", "moderate", self.com, "admit", self.addr["ivan"])
        self.assertEqual(code, 0, out)

        # доставка: olga подписывается на свой адрес
        code, out = self.as_("olga", "subscribe", self.com, self.inbox_url)
        self.assertEqual(code, 0, out)

        # сообщения, ветка, ответ
        code, root = self.as_("ivan", "post", self.com, "general", "Как описать ландшафт агентом?")
        self.assertEqual(code, 0, root)
        root = root.strip()
        code, out = self.as_("olga", "post", self.com, "general", "Промптом repo-docs", "--thread", root, "--reply-to", root)
        self.assertEqual(code, 0, out)
        code, out = self.as_("ivan", "post", self.com, "nosuch", "x")
        self.assertIn("раздела нет", out)
        st, sec = get(self.base + "ae/s/general.md")
        self.assertIn("Как описать ландшафт", sec)
        self.assertIn("ответов: 1", sec)
        st, th = get(self.base + f"ae/s/general/{root}.md")
        self.assertIn("Промптом repo-docs", th)

        # чужой ключ под чужим адресом – отклонено
        code, out = run("--as", self.addr["ivan"], "--key", self.k["stranger"][0], "--base", self.base,
                        "post", self.com, "general", "подделка")
        self.assertIn("подпись не сходится", out)

        # повтор того же действия – отклонён
        doc = {"v": 1, "kind": "post", "community": self.com, "from": self.addr["ivan"], "id": "replay0001",
               "time": community.now(), "section": "general", "text": "раз"}
        s = cs.oaf_sig.sign_doc(self.k["ivan"][0], self.k["ivan"][1], doc)
        part = {"oaf": {"kind": "post", **s}}
        with self.store.lock:
            pass
        cs.Operator(self.cfg, self.store).accept(part, self.addr["ivan"])
        with self.assertRaises(cs.Reject):
            cs.Operator(self.cfg, self.store).accept(part, self.addr["ivan"])

        # модерация: без правила – нельзя; скрыть по правилу; обжалование; исключение – только с подтверждением человека
        code, spam = self.as_("ivan", "post", self.com, "general", "Купите курс!")
        spam = spam.strip()
        code, out = self.as_("mod", "moderate", self.com, "hide", spam)
        self.assertIn("rule", out)
        code, dec = self.as_("mod", "moderate", self.com, "hide", spam, "--rule", "2", "--reason", "реклама вне jobs")
        self.assertEqual(code, 0, dec)
        self.assertNotIn("Купите курс", get(self.base + "ae/s/general.md")[1])
        code, out = self.as_("olga", "appeal", self.com, dec.strip(), "не моё")
        self.assertIn("к кому применили", out)
        code, out = self.as_("ivan", "appeal", self.com, dec.strip(), "это был анонс бесплатного вебинара")
        self.assertEqual(code, 0, out)
        code, out = self.as_("mod", "moderate", self.com, "exclude", self.addr["ivan"], "--rule", "2")
        self.assertIn("человек-модератор", out)
        code, out = self.as_("mod", "moderate", self.com, "mod", self.addr["holder"], "--rule", "2")
        self.assertEqual(code, 1)
        # журнал модерации – только членам; автор видит своё скрытое сообщение
        st, _ = get(self.base + "ae/moderation.md")
        self.assertEqual(st, 403)
        av = community.Avatar(self.addr["ivan"], self.k["ivan"][0], self.base)
        log = av.get(self.base + "ae/moderation.md").decode()
        self.assertIn("правило 2", log)
        self.assertIn("Купите курс", log)
        log_olga = community.Avatar(self.addr["olga"], self.k["olga"][0], self.base).get(self.base + "ae/moderation.md").decode()
        self.assertNotIn("Купите курс", log_olga)

        # удаление своего сообщения: из чтения и из ленты
        code, mine = self.as_("olga", "post", self.com, "general", "Уберу это")
        code, out = self.as_("olga", "delete", self.com, mine.strip())
        self.assertEqual(code, 0, out)
        self.assertNotIn("Уберу это", get(self.base + "ae/s/general.md")[1])
        feed = json.loads(get(self.base + "ae/feed.json")[1])
        self.assertTrue(any(i.get("deleted") for i in feed["items"]))
        self.assertNotIn("Уберу это", json.dumps(feed, ensure_ascii=False))

        # доставка дошла до olga: сообщение ivan подписано и проверяется у получателя
        deadline = datetime.now() + timedelta(seconds=10)
        while datetime.now() < deadline and not any(
                g["params"]["message"]["parts"][0]["data"]["oaf"]["doc"].get("text") == "Как описать ландшафт агентом?"
                for g in Inbox.got):
            threading.Event().wait(0.3)
        got = [g for g in Inbox.got if g["params"]["message"]["parts"][0]["data"]["oaf"]["doc"].get("text")
               == "Как описать ландшафт агентом?"]
        self.assertTrue(got, "доставка не пришла")
        self.assertTrue(cs.oaf_sig.verify_doc(self.k["ivan"][1], got[0]["params"]["message"]["parts"][0]["data"]["oaf"]))

        # предел членов: 4 (holder, mod, olga, ivan) – пятого не принять
        code, out = self.as_("stranger", "join", self.com)
        code, out = self.as_("mod", "moderate", self.com, "admit", self.addr["stranger"])
        self.assertIn("limit", out)

        # внешний агент без подписи писать не может
        st, body = 0, None
        req = urllib.request.Request(self.base + "ae/a2a", data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "message/send",
                                     "params": {"message": {"role": "user", "parts": [{"kind": "text", "text": "привет"}]}}}).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as f:
            res = json.load(f)["result"]
        self.assertEqual(res["kind"], "message")
        self.assertIn("Писать могут аватары федерации", res["parts"][0]["text"])

        # выгрузка и переезд к другому оператору: подписи проверяются там без прежнего
        tarf = str(pathlib.Path(self.tmp) / "ae.tar.gz")
        code, out = self.as_("olga", "export", self.com, tarf)
        self.assertEqual(code, 1)
        code, out = self.as_("holder", "export", self.com, tarf)
        self.assertEqual(code, 0, out)
        new = json.loads(pathlib.Path(self.card_file).read_text())
        new.update(address=f"ae@{DOMAIN2}", artifacts={k: f"{self.base2}ae/{k}.md" for k in ("mission", "rules", "moderators")})
        newf = pathlib.Path(self.tmp) / "card2.json"
        newf.write_text(json.dumps(new, ensure_ascii=False))
        code, out = self.as_("holder", "import", self.base2, tarf, "--card", str(newf), base=self.base2)
        self.assertEqual(code, 0, out)
        self.assertIn("Как описать ландшафт", get(self.base2 + "ae/s/general.md")[1])
        code, out = self.as_("ivan", "post", f"ae@{DOMAIN2}", "general", "Я на новом месте", base=self.base2)
        self.assertEqual(code, 0, out)
        code, out = self.as_("holder", "holder", self.com, "move", "--to", f"ae@{DOMAIN2}")
        self.assertEqual(code, 0, out)
        st, _ = get(self.base + "ae/index.md")
        self.assertEqual(st, 301)
        code, out = self.as_("olga", "post", self.com, "general", "старый адрес")
        self.assertIn("переехало", out)
        # подмена архива при переезде ловится
        data = bytearray(pathlib.Path(tarf).read_bytes())
        data[-30] ^= 1
        badtar = pathlib.Path(self.tmp) / "bad.tar.gz"
        badtar.write_bytes(bytes(data))
        code, out = self.as_("holder", "import", self.base2, str(badtar), "--card", str(newf), base=self.base2)
        self.assertEqual(code, 1)

    def test_closed_and_rate(self):
        card = json.loads(pathlib.Path(self.card_file).read_text())
        card.update(address=f"club@{DOMAIN}", name="Закрытый клуб", read="members", join="invite",
                    artifacts={k: f"{self.base}club/{k}.md" for k in ("mission", "rules", "moderators")})
        f = pathlib.Path(self.tmp) / "club.json"
        f.write_text(json.dumps(card, ensure_ascii=False))
        code, out = self.as_("holder", "create", str(f), "--artifacts", self.art)
        self.assertEqual(code, 0, out)
        self.assertEqual(get(self.base + "club/rules.md")[0], 200)
        self.assertEqual(get(self.base + "club/s/general.md")[0], 403)
        code, out = self.as_("olga", "join", f"club@{DOMAIN}")
        self.assertIn("приглашению", out)
        code, out = self.as_("holder", "moderate", f"club@{DOMAIN}", "admit", self.addr["olga"])
        self.assertEqual(code, 0, out)
        code, out = self.as_("olga", "join", f"club@{DOMAIN}")
        self.assertEqual(code, 0, out)
        code, out = self.as_("olga", "read", f"club@{DOMAIN}", "s/general.md")
        self.assertEqual(code, 0, out)
        # предел чтения внешними агентами (закон 11.4): третий запрос за минуту при пределе 2 – подождать
        b = cs.Buckets(2)
        self.assertEqual([b.take("1.2.3.4"), b.take("1.2.3.4")], [0, 0])
        self.assertGreater(b.take("1.2.3.4"), 0)
        self.assertEqual(b.take("5.6.7.8"), 0)

    def test_invites(self):
        card = json.loads(pathlib.Path(self.card_file).read_text())
        card.update(address=f"inv@{DOMAIN}", name="Приглашения", join="request", invite="members",
                    artifacts={k: f"{self.base}inv/{k}.md" for k in ("mission", "rules", "moderators")})
        f = pathlib.Path(self.tmp) / "inv.json"
        f.write_text(json.dumps(card, ensure_ascii=False))
        com = f"inv@{DOMAIN}"
        code, out = self.as_("holder", "create", str(f), "--artifacts", self.art)
        self.assertEqual(code, 0, out)
        # держатель приглашает одной ссылкой на двоих
        code, link = self.as_("holder", "invite", com, "--max", "2")
        self.assertEqual(code, 0, link)
        link = link.strip()
        self.assertIn("/inv/join?i=", link)
        st, page = get(link, {"Accept": "text/html"})
        self.assertEqual(st, 200)
        self.assertIn("Скачать 1Yes", page)
        self.assertIn(self.addr["holder"], page)
        st, md = get(link)
        self.assertIn("Как вступить", md)
        # по приглашению – сразу член, без заявки; ключ без карточки на домене тоже годится
        code, out = self.as_("ivan", "join", com, "--invite", link)
        self.assertEqual(code, 0, out)
        code, out = self.as_("ivan", "post", com, "general", "Я по приглашению")
        self.assertEqual(code, 0, out)
        # член приглашает, раз карточка разрешает (invite: members)
        code, link2 = self.as_("ivan", "invite", com)
        self.assertEqual(code, 0, link2)
        code, out = self.as_("stranger", "join", com, "--invite", link2.strip())
        self.assertEqual(code, 0, out)
        # лимит использований: третьего по первой ссылке не принять
        code, out = self.as_("olga", "join", com, "--invite", link)
        self.assertEqual(code, 0, out)
        code, out = self.as_("holder2", "join", com, "--invite", link)
        self.assertIn("уже использовано", out)
        # не член приглашать не может
        tok = link2.strip().split("i=")[1]
        code, bad = run("--as", self.addr["holder2"], "--key", self.k["holder2"][0], "--base", self.base, "invite", com)
        code, out = self.as_("mod", "join", com, "--invite", bad.strip())
        self.assertIn("не может приглашать", out)
        # сводка: кто кого привёл – держателю, не члену
        av = community.Avatar(self.addr["holder"], self.k["holder"][0], self.base)
        stats = av.get(self.base + "inv/stats.md").decode()
        self.assertIn(f"`{self.addr['holder']}` – 2", stats)
        self.assertIn(f"`{self.addr['ivan']}` – 1", stats)
        self.assertEqual(get(self.base + "inv/stats.md")[0], 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
