#!/usr/bin/env python3
"""Оператор сообществ – эталонная реализация минимума закона 11.10 (protocols/community.md).

    python3 tools/community_server.py            # настройки – переменные окружения ниже

Только стандартная библиотека Python: HTTP, SQLite, проверка подписей – tools/oaf_sig.py.

Переменные окружения:
  OAF_COMM_DB          файл SQLite (по умолчанию ./communities.db)
  OAF_COMM_HOST, _PORT адрес и порт (127.0.0.1:8790)
  OAF_COMM_BASE        внешний адрес, например https://communities.dev.2yes.pro/
  OAF_COMM_DOMAIN      домен адресов сообществ (communities.dev.2yes.pro)
  OAF_COMM_OPERATOR    участник-оператор (1yes)
  OAF_COMM_SUPPORT     аватар поддержки (support@1yes.pro)
  OAF_COMM_KEYS        отпечатки ключей участника для /.well-known/oaf.json, через пробел
  OAF_COMM_FREE        JSON бесплатного предела: {"members":1000,"posts_per_day":2000,"storage_gb":1,
                       "external_reads_per_min":60}
  OAF_COMM_QUEUE_DAYS  сколько дней держать доставку недоступному аватару (7)
  OAF_COMM_BOOTSTRAP   известные оператору аватары: "адрес=ssh-ed25519 AAAA…;адрес=…" – пока нет журнала
                       выдачи ключей (закон 2.4), это единственный способ принять ключ без карточки на домене
  OAF_COMM_FETCH       1 – искать ключ аватара по его домену (/.well-known/oaf.json → карточка A2A)
  OAF_COMM_CLASSIFIER  JSON {"<ось>": ["код", …]} – коды для проверки карточек (закон 11.13); нет – не проверять
"""
import gzip
import io
import json
import os
import pathlib
import re
import sqlite3
import sys
import tarfile
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import oaf_sig  # noqa: E402

EXT_URI = "https://github.com/1yes-pro/federation/blob/main/protocols/avatar.md"
ADDR = re.compile(r"^[a-z0-9][a-z0-9-]*@[a-z0-9.-]+\.[a-z]{2,}$")
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}$")
ACTION_ID = re.compile(r"^[0-9A-Za-z_-]{8,64}$")
SKEW = timedelta(minutes=10)
MAX_TEXT = 64 * 1024
PAGE = 50
RULES_NOTICE = timedelta(days=7)
LONG_MUTE = timedelta(days=7)


def now():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


class Reject(Exception):
    """Действие отклонено: ответ A2A `rejected` с причиной (protocols/community.md, «Обмен»)."""


class Config:
    def __init__(self, env=os.environ):
        self.db = env.get("OAF_COMM_DB", "communities.db")
        self.host = env.get("OAF_COMM_HOST", "127.0.0.1")
        self.port = int(env.get("OAF_COMM_PORT", "8790"))
        self.domain = env.get("OAF_COMM_DOMAIN", "communities.localhost.test")
        self.base = env.get("OAF_COMM_BASE", f"http://{self.host}:{self.port}/").rstrip("/") + "/"
        self.operator = env.get("OAF_COMM_OPERATOR", "1yes")
        self.support = env.get("OAF_COMM_SUPPORT", "support@1yes.pro")
        self.keys = env.get("OAF_COMM_KEYS", "").split()
        self.free = {"members": 1000, "posts_per_day": 2000, "storage_gb": 1, "external_reads_per_min": 60}
        self.free.update(json.loads(env.get("OAF_COMM_FREE", "{}")))
        self.queue_days = int(env.get("OAF_COMM_QUEUE_DAYS", "7"))
        self.bootstrap = {}
        for pair in filter(None, (p.strip() for p in env.get("OAF_COMM_BOOTSTRAP", "").split(";"))):
            addr, key = pair.split("=", 1)
            self.bootstrap[addr.strip()] = key.strip()
        self.fetch = env.get("OAF_COMM_FETCH", "0") == "1"
        cls = env.get("OAF_COMM_CLASSIFIER")
        self.classifier = {k: set(v) for k, v in json.load(open(cls)).items()} if cls else None


SCHEMA = """
CREATE TABLE IF NOT EXISTS communities(name TEXT PRIMARY KEY, card TEXT, created TEXT, moved_to TEXT, closed INT DEFAULT 0);
CREATE TABLE IF NOT EXISTS members(community TEXT, address TEXT, key TEXT, role TEXT, status TEXT, muted_until TEXT,
  since TEXT, PRIMARY KEY(community, address));
CREATE TABLE IF NOT EXISTS actions(seq INTEGER PRIMARY KEY AUTOINCREMENT, community TEXT, id TEXT, kind TEXT, author TEXT,
  doc TEXT, key TEXT, sig TEXT, time TEXT, state TEXT DEFAULT 'ok', size INT, hash TEXT, UNIQUE(community, id));
CREATE TABLE IF NOT EXISTS artifacts(community TEXT, name TEXT, version INT, text TEXT, effective TEXT, author TEXT,
  seq INT, PRIMARY KEY(community, name, version));
CREATE TABLE IF NOT EXISTS push(community TEXT, address TEXT, url TEXT, token TEXT, PRIMARY KEY(community, address));
CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY AUTOINCREMENT, community TEXT, address TEXT, seq INT,
  tries INT DEFAULT 0, next_at TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS known_keys(address TEXT PRIMARY KEY, key TEXT, source TEXT, fetched TEXT);
CREATE INDEX IF NOT EXISTS actions_kind ON actions(community, kind, time);
"""
MIGRATIONS = [("members", "via", "TEXT"), ("members", "invite", "TEXT")]


class Store:
    """Все записи – под одним замком: оператор один, писатель один."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.lock = threading.RLock()
        self.db = sqlite3.connect(cfg.db, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        for table, col, typ in MIGRATIONS:
            if col not in [r[1] for r in self.db.execute(f"PRAGMA table_info({table})")]:
                self.db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {typ}")
        for addr, key in cfg.bootstrap.items():
            self.db.execute("INSERT OR REPLACE INTO known_keys VALUES(?,?,?,?)", (addr, key, "operator", iso(now())))
        self.db.commit()

    def q(self, sql, *a):
        with self.lock:
            return self.db.execute(sql, a).fetchall()

    def one(self, sql, *a):
        r = self.q(sql, *a)
        return r[0] if r else None

    # --- ключи аватаров --------------------------------------------------------------------------------------------

    def resolve(self, address):
        """Ключ аватара: известный оператору, иначе – по домену адреса (protocols/avatar.md, «Адрес и поиск»)."""
        r = self.one("SELECT key FROM known_keys WHERE address=?", address)
        if r:
            return r["key"]
        if not self.cfg.fetch:
            return None
        try:
            name, domain = address.split("@", 1)
            with urllib.request.urlopen(f"https://{domain}/.well-known/oaf.json", timeout=5) as f:
                idx = json.load(f)
            card_url = next(a["card"] for a in idx.get("avatars", []) if a.get("name") == name)
            with urllib.request.urlopen(card_url, timeout=5) as f:
                card = json.load(f)
            ext = next(e for e in card.get("capabilities", {}).get("extensions", []) if e.get("uri") == EXT_URI)
            params = ext["params"]
            if params.get("address") != address:
                return None
            key = params["key"]
            oaf_sig.fingerprint(key)
        except Exception:
            return None
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO known_keys VALUES(?,?,?,?)", (address, key, "domain", iso(now())))
            self.db.commit()
        return key

    def member(self, community, address):
        return self.one("SELECT * FROM members WHERE community=? AND address=?", community, address)

    def key_for(self, community, address):
        m = self.member(community, address) if community else None
        if m and m["key"]:
            return m["key"]
        return self.resolve(address)

    # --- чтение ----------------------------------------------------------------------------------------------------

    def community(self, name):
        r = self.one("SELECT * FROM communities WHERE name=?", name)
        if not r:
            return None
        d = dict(r)
        d["card"] = json.loads(d["card"])
        return d

    def artifact(self, community, name, at=None):
        at = iso(at or now())
        return self.one("SELECT * FROM artifacts WHERE community=? AND name=? AND effective<=? ORDER BY version DESC LIMIT 1",
                        community, name, at)

    def upcoming(self, community, name):
        return self.one("SELECT * FROM artifacts WHERE community=? AND name=? AND effective>? ORDER BY version DESC LIMIT 1",
                        community, name, iso(now()))

    def usage(self, community):
        posts = self.one("SELECT COUNT(*) n FROM actions WHERE community=? AND kind='post' AND time>?", community,
                         iso(now() - timedelta(days=1)))["n"]
        size = (self.one("SELECT COALESCE(SUM(size),0) s FROM actions WHERE community=?", community)["s"]
                + self.one("SELECT COALESCE(SUM(LENGTH(text)),0) s FROM artifacts WHERE community=?", community)["s"])
        members = self.one("SELECT COUNT(*) n FROM members WHERE community=? AND status='active'", community)["n"]
        return {"posts_per_day": posts, "storage_bytes": size, "members": members}


# --- проверка карточки -----------------------------------------------------------------------------------------------

CARD_REQUIRED = ["v", "address", "name", "holder", "operator", "since", "language", "jurisdictions", "read", "join",
                 "license", "classes", "artifacts", "sig"]


def check_card(cfg, card, holder):
    miss = [k for k in CARD_REQUIRED if k not in card]
    if miss:
        raise Reject(f"в карточке нет полей: {', '.join(miss)} (закон 11.2)")
    name, _, domain = card["address"].partition("@")
    if not ADDR.match(card["address"]) or not NAME.match(name):
        raise Reject("адрес сообщества – имя@домен, имя – латиница в нижнем регистре, цифры и дефис")
    if domain != cfg.domain:
        raise Reject(f"адрес на чужом домене: этот оператор держит сообщества на {cfg.domain}")
    if card["operator"] != cfg.operator:
        raise Reject(f"operator в карточке – {card['operator']}, а здесь {cfg.operator}")
    if card["holder"] != holder:
        raise Reject("holder в карточке не совпадает с автором распоряжения")
    if card["read"] not in ("open", "members") or card["join"] not in ("open", "request", "invite"):
        raise Reject("read – open или members, join – open, request или invite (закон 11.4, 11.6)")
    for k in ("mission", "rules", "moderators"):
        if k not in card["artifacts"]:
            raise Reject(f"нет обязательного артефакта {k} (закон 11.2)")
    if cfg.classifier is not None:
        if "topic" in cfg.classifier and not card["classes"].get("topic"):
            raise Reject("нет кода темы classes.topic (закон 11.13)")
        for axis, codes in card["classes"].items():
            bad = [c for c in codes if axis in cfg.classifier and c not in cfg.classifier[axis]]
            if bad:
                raise Reject(f"коды {', '.join(bad)} не найдены на оси {axis} классификатора")
    if card.get("invite", "moderators") not in ("moderators", "members"):
        raise Reject("invite – moderators или members: кто может приглашать ссылкой")
    sections = card.get("sections") or []
    if not sections or any(not NAME.match(s) for s in sections):
        raise Reject("нужен хотя бы один раздел, имена – латиница в нижнем регистре, цифры и дефис")


def card_sig_ok(card, key):
    body = {k: v for k, v in card.items() if k != "sig"}
    sig = card.get("sig") or {}
    return sig.get("key") == oaf_sig.fingerprint(key) and oaf_sig.verify(key, oaf_sig.canonical(body), sig.get("value", ""))


# --- действия --------------------------------------------------------------------------------------------------------


class Operator:
    def __init__(self, cfg, store):
        self.cfg, self.s = cfg, store

    def accept(self, part, meta_from=None):
        """Проверить и применить подписанное действие. Возвращает (seq, community)."""
        o = part.get("oaf") if isinstance(part, dict) else None
        if not o or not isinstance(o.get("doc"), dict):
            raise Reject("нет действия федерации: часть данных {\"oaf\": {kind, doc, key, sig}}")
        doc = o["doc"]
        for k in ("v", "kind", "community", "from", "id", "time"):
            if k not in doc:
                raise Reject(f"в документе нет поля {k}")
        if o.get("kind") != doc["kind"]:
            raise Reject("kind части и документа различаются")
        if meta_from and meta_from != doc["from"]:
            raise Reject("metadata.oaf.from не совпадает с from документа")
        if not ADDR.match(doc["from"]) or not ACTION_ID.match(str(doc["id"])):
            raise Reject("from – адрес аватара имя@домен, id – 8–64 символа [0-9A-Za-z_-]")
        try:
            t = parse_time(doc["time"])
        except Exception:
            raise Reject("time – RFC 3339 UTC")
        if abs(now() - t) > SKEW:
            raise Reject("время документа расходится с временем оператора больше чем на 10 минут")
        cname = doc["community"].split("@")[0]
        kind = doc["kind"]
        with self.s.lock:
            com = self.s.community(cname)
            if kind == "create":
                if com:
                    raise Reject("сообщество с таким адресом уже есть")
                key = self.s.resolve(doc["from"])
            else:
                if not com:
                    raise Reject("сообщества нет у этого оператора")
                if com["moved_to"]:
                    raise Reject(f"сообщество переехало: {com['moved_to']}")
                if com["closed"]:
                    raise Reject("сообщество закрыто держателем")
                if doc["community"] != com["card"]["address"]:
                    raise Reject("адрес сообщества в документе не совпадает")
                key = self.s.key_for(cname, doc["from"])
                if not key and kind == "join" and doc.get("key"):
                    key = doc["key"]  # ключ без карточки на домене – только по заявке или приглашению (ниже)
            if not key:
                raise Reject("ключ аватара неизвестен: нет карточки аватара на его домене и оператор его не знает")
            if not oaf_sig.verify_doc(key, o):
                raise Reject("подпись не сходится с ключом аватара")
            if self.s.one("SELECT 1 FROM actions WHERE community=? AND id=?", cname, doc["id"]):
                raise Reject("действие с таким id уже принято")
            getattr(self, "do_" + kind.replace("-", "_"), self.unknown)(com, cname, doc, key)
            size = len(json.dumps(doc, ensure_ascii=False).encode())
            cur = self.s.db.execute(
                "INSERT INTO actions(community,id,kind,author,doc,key,sig,time,size,hash) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (cname, doc["id"], kind, doc["from"], json.dumps(doc, ensure_ascii=False), o["key"], o["sig"],
                 doc["time"], size, oaf_sig.hashlib.sha256(oaf_sig.canonical(doc)).hexdigest()))
            seq = cur.lastrowid
            self.after(cname, kind, doc, seq)
            self.queue(cname, seq, doc["from"])
            self.s.db.commit()
            return seq, cname

    def unknown(self, com, cname, doc, key):
        raise Reject(f"неизвестное действие {doc['kind']}")

    # роли

    def role(self, cname, address):
        m = self.s.member(cname, address)
        return m["role"] if m and m["status"] == "active" else None

    def need(self, cname, address, *roles):
        r = self.role(cname, address)
        if r not in roles:
            raise Reject("нет права: " + {"holder": "только держатель", "moderator": "только модератор или держатель",
                                         "member": "только член сообщества"}[roles[-1]])
        return r

    # создание и держатель

    def do_create(self, com, cname, doc, key):
        card = doc.get("card") or {}
        check_card(self.cfg, card, doc["from"])
        if card["address"] != doc["community"]:
            raise Reject("адрес в карточке не совпадает с адресом документа")
        if not card_sig_ok(card, key):
            raise Reject("карточка не подписана ключом держателя")
        self.s.db.execute("INSERT INTO communities(name,card,created) VALUES(?,?,?)",
                          (cname, json.dumps(card, ensure_ascii=False), iso(now())))
        self.s.db.execute("INSERT INTO members(community,address,key,role,status,muted_until,since) VALUES(?,?,?,?,?,?,?)",
                          (cname, doc["from"], key, "holder", "active", None, iso(now())))

    def do_card(self, com, cname, doc, key):
        self.need(cname, doc["from"], "holder")
        card = doc.get("card") or {}
        check_card(self.cfg, card, doc["from"])
        if card["address"] != com["card"]["address"]:
            raise Reject("адрес сообщества меняется только переездом")
        if not card_sig_ok(card, key):
            raise Reject("карточка не подписана ключом держателя")
        self.s.db.execute("UPDATE communities SET card=? WHERE name=?", (json.dumps(card, ensure_ascii=False), cname))

    def do_holder(self, com, cname, doc, key):
        self.need(cname, doc["from"], "holder")
        act = doc.get("action")
        if act == "moderators":
            for a in doc.get("add", []):
                addr = a["address"] if isinstance(a, dict) else a
                m = self.s.member(cname, addr)
                k = (a.get("key") if isinstance(a, dict) else None) or (m and m["key"]) or self.s.resolve(addr)
                if not k:
                    raise Reject(f"ключ модератора {addr} неизвестен – передайте key")
                self.s.db.execute("INSERT OR REPLACE INTO members(community,address,key,role,status,muted_until,since) VALUES(?,?,?,?,?,?,?)",
                                  (cname, addr, k, "moderator", "active", None, m["since"] if m else iso(now())))
            for addr in doc.get("remove", []):
                self.s.db.execute("UPDATE members SET role='member' WHERE community=? AND address=? AND role='moderator'",
                                  (cname, addr))
        elif act == "transfer":
            to, k = doc.get("to"), doc.get("key")
            if not to or not k:
                raise Reject("transfer: нужны to и key нового держателя")
            self.s.db.execute("UPDATE members SET role='moderator' WHERE community=? AND role='holder'", (cname,))
            self.s.db.execute("INSERT OR REPLACE INTO members(community,address,key,role,status,muted_until,since) VALUES(?,?,?,?,?,?,?)",
                              (cname, to, k, "holder", "active", None, iso(now())))
            card = dict(com["card"], holder=to)
            self.s.db.execute("UPDATE communities SET card=? WHERE name=?", (json.dumps(card, ensure_ascii=False), cname))
        elif act == "move":
            to = doc.get("to")
            if not to or not ADDR.match(to):
                raise Reject("move: нужен новый адрес to")
            self.s.db.execute("UPDATE communities SET moved_to=? WHERE name=?", (to, cname))
        elif act == "close":
            self.s.db.execute("UPDATE communities SET closed=1 WHERE name=?", (cname,))
        else:
            raise Reject("holder: action – moderators, transfer, move или close")

    def do_rekey(self, com, cname, doc, key):
        new = doc.get("key")
        try:
            oaf_sig.fingerprint(new)
        except Exception:
            raise Reject("rekey: key – новый ключ ssh-ed25519")
        self.s.db.execute("UPDATE members SET key=? WHERE community=? AND address=?", (new, cname, doc["from"]))

    # члены

    def limit(self, cname, what):
        u = self.s.usage(cname)
        free = self.cfg.free
        if what == "members" and u["members"] >= free["members"]:
            raise Reject(f"limit: членов больше бесплатного предела {free['members']} (закон 11.11)")
        if what == "post":
            if u["posts_per_day"] >= free["posts_per_day"]:
                raise Reject(f"limit: сообщений за сутки больше {free['posts_per_day']} (закон 11.11)")
            if u["storage_bytes"] >= free["storage_gb"] * 1e9:
                raise Reject(f"limit: хранилище больше {free['storage_gb']} ГБ (закон 11.11)")

    def check_invite(self, com, cname, inv):
        """Приглашение ссылкой: подписанный приглашающим документ (protocols/community.md, «Приглашение»)."""
        d = (inv or {}).get("doc") or {}
        if d.get("kind") != "invite" or d.get("community") != com["card"]["address"]:
            raise Reject("приглашение не к этому сообществу")
        inviter = d.get("from", "")
        allowed = ("holder", "moderator", "member") if com["card"].get("invite") == "members" else ("holder", "moderator")
        if self.role(cname, inviter) not in allowed:
            raise Reject("приглашающий не может приглашать в это сообщество")
        k = self.s.key_for(cname, inviter)
        if not k or not oaf_sig.verify_doc(k, inv):
            raise Reject("подпись приглашения не сходится")
        if d.get("expires") and parse_time(d["expires"]) < now():
            raise Reject("срок приглашения истёк")
        iid = oaf_sig.hashlib.sha256(oaf_sig.canonical(d)).hexdigest()[:16]
        if d.get("max"):
            used = self.s.one("SELECT COUNT(*) n FROM members WHERE community=? AND invite=?", cname, iid)["n"]
            if used >= int(d["max"]):
                raise Reject("приглашение уже использовано")
        return inviter, iid

    def do_join(self, com, cname, doc, key):
        m = self.s.member(cname, doc["from"])
        mode = com["card"]["join"]
        if m and m["status"] == "active":
            raise Reject("уже член сообщества")
        if m and m["status"] == "excluded":
            raise Reject("исключён модератором – обжалование: действие appeal")
        if doc.get("invite"):
            inviter, iid = self.check_invite(com, cname, doc["invite"])
            self.limit(cname, "members")
            self.s.db.execute("INSERT OR REPLACE INTO members(community,address,key,role,status,muted_until,since,via,invite) "
                              "VALUES(?,?,?,?,?,?,?,?,?)", (cname, doc["from"], key, "member", "active", None, iso(now()),
                                                          inviter, iid))
            return
        if m and m["status"] == "invited":
            if m["key"] != key:
                raise Reject("приглашение выдано на другой ключ")
            self.limit(cname, "members")
            self.s.db.execute("UPDATE members SET status='active', since=? WHERE community=? AND address=?",
                              (iso(now()), cname, doc["from"]))
            return
        known = self.s.resolve(doc["from"])
        if mode == "open" and known:
            self.limit(cname, "members")
            self.s.db.execute("INSERT OR REPLACE INTO members(community,address,key,role,status,muted_until,since) VALUES(?,?,?,?,?,?,?)",
                              (cname, doc["from"], key, "member", "active", None, iso(now())))
        elif mode == "invite" and not m:
            raise Reject("вступление по приглашению: попросите модератора о приглашении (admit)")
        else:
            # заявка: свободное вступление без карточки аватара на домене тоже идёт заявкой
            self.s.db.execute("INSERT OR REPLACE INTO members(community,address,key,role,status,muted_until,since) VALUES(?,?,?,?,?,?,?)",
                              (cname, doc["from"], key, "member", "pending", None, iso(now())))

    def do_leave(self, com, cname, doc, key):
        if self.role(cname, doc["from"]) == "holder":
            raise Reject("держатель не выходит – сначала передать сообщество (holder transfer)")
        self.s.db.execute("UPDATE members SET status='left', role='member' WHERE community=? AND address=?",
                          (cname, doc["from"]))

    def do_subscribe(self, com, cname, doc, key):
        self.need(cname, doc["from"], "holder", "moderator", "member")
        url = doc.get("url")
        if url and not url.startswith("https://") and not url.startswith("http://127.0.0.1"):
            raise Reject("url доставки – https")
        if url:
            self.s.db.execute("INSERT OR REPLACE INTO push VALUES(?,?,?,?)", (cname, doc["from"], url, doc.get("token")))
        else:
            self.s.db.execute("DELETE FROM push WHERE community=? AND address=?", (cname, doc["from"]))

    # сообщения

    def do_post(self, com, cname, doc, key):
        self.need(cname, doc["from"], "holder", "moderator", "member")
        m = self.s.member(cname, doc["from"])
        if m["muted_until"] and parse_time(m["muted_until"]) > now():
            raise Reject(f"запрет писать до {m['muted_until']} (решение модератора)")
        if doc.get("section") not in (com["card"].get("sections") or []):
            raise Reject("такого раздела нет в карточке")
        text = doc.get("text")
        if not isinstance(text, str) or not text.strip():
            raise Reject("пустое сообщение")
        if len(text.encode()) > MAX_TEXT:
            raise Reject("сообщение больше 64 КБ")
        for k in ("thread", "reply_to"):
            if doc.get(k):
                p = self.s.one("SELECT doc FROM actions WHERE community=? AND id=? AND kind='post'", cname, doc[k])
                if not p:
                    raise Reject(f"{k}: сообщения {doc[k]} нет")
                if k == "thread" and json.loads(p["doc"]).get("thread"):
                    raise Reject("thread – id первого сообщения ветки")
        self.limit(cname, "post")

    def own_post(self, cname, doc):
        p = self.s.one("SELECT * FROM actions WHERE community=? AND id=? AND kind='post'", cname, doc.get("target", ""))
        if not p:
            raise Reject("сообщения нет")
        if p["author"] != doc["from"]:
            raise Reject("править и удалять можно только своё сообщение")
        if p["state"] == "deleted":
            raise Reject("сообщение уже удалено")
        return p

    def do_edit(self, com, cname, doc, key):
        self.own_post(cname, doc)
        if not isinstance(doc.get("text"), str) or not doc["text"].strip() or len(doc["text"].encode()) > MAX_TEXT:
            raise Reject("новый текст – непустой, до 64 КБ")

    def do_delete(self, com, cname, doc, key):
        p = self.own_post(cname, doc)
        # закон 11.9: убрать из чтения и выгрузок, оставить отпечаток
        self.s.db.execute("UPDATE actions SET state='deleted', doc=NULL, sig=NULL, size=0 WHERE seq=?", (p["seq"],))
        self.s.db.execute("UPDATE actions SET doc=NULL, sig=NULL, size=0, state='deleted' "
                          "WHERE community=? AND kind='edit' AND author=? AND json_extract(doc,'$.target')=?",
                          (cname, doc["from"], p["id"]))

    # модерация

    def do_moderate(self, com, cname, doc, key):
        self.need(cname, doc["from"], "holder", "moderator")
        act, target = doc.get("action"), doc.get("target")
        if act in ("warn", "hide", "mute", "exclude") and not doc.get("rule"):
            raise Reject("модератор называет нарушенное правило: поле rule (закон 11.7)")
        if act in ("hide", "restore") and target and "@" not in target:
            p = self.s.one("SELECT * FROM actions WHERE community=? AND id=? AND kind='post'", cname, target)
            if not p:
                raise Reject("сообщения нет")
            if p["state"] != "deleted":
                self.s.db.execute("UPDATE actions SET state=? WHERE seq=?", ("hidden" if act == "hide" else "ok", p["seq"]))
            return
        if not target or "@" not in target:
            raise Reject("target – адрес аватара или id сообщения")
        m = self.s.member(cname, target)
        if act == "admit":
            k = doc.get("key") or (m and m["key"]) or self.s.resolve(target)
            if not k:
                raise Reject("admit: ключ аватара неизвестен – передайте key")
            if m and m["status"] == "pending":
                self.limit(cname, "members")
                self.s.db.execute("UPDATE members SET status='active', since=? WHERE community=? AND address=?",
                                  (iso(now()), cname, target))
            elif not m or m["status"] in ("left",):
                self.s.db.execute("INSERT OR REPLACE INTO members(community,address,key,role,status,muted_until,since) VALUES(?,?,?,?,?,?,?)",
                                  (cname, target, k, "member", "invited", None, iso(now())))
            else:
                raise Reject(f"admit: статус аватара – {m['status']}")
            return
        if not m:
            raise Reject("аватар не состоит в сообществе")
        if m["role"] == "holder":
            raise Reject("меры к держателю не применяются")
        if m["role"] == "moderator" and self.role(cname, doc["from"]) != "holder":
            raise Reject("меры к модератору применяет держатель")
        if act == "warn":
            return
        if act == "mute":
            until = parse_time(doc.get("until", ""))
            if until - now() > LONG_MUTE and not doc.get("confirmed_by_human"):
                raise Reject("запрет дольше 7 дней подтверждает человек-модератор: confirmed_by_human (закон 11.7)")
            self.s.db.execute("UPDATE members SET muted_until=? WHERE community=? AND address=?", (iso(until), cname, target))
        elif act == "exclude":
            if not doc.get("confirmed_by_human"):
                raise Reject("исключение подтверждает человек-модератор: confirmed_by_human (закон 11.7)")
            self.s.db.execute("UPDATE members SET status='excluded', role='member' WHERE community=? AND address=?",
                              (cname, target))
        elif act == "restore":
            self.s.db.execute("UPDATE members SET muted_until=NULL, status=CASE WHEN status='excluded' THEN 'active' "
                              "ELSE status END WHERE community=? AND address=?", (cname, target))
        else:
            raise Reject("action – warn, hide, mute, exclude, restore или admit")

    def do_appeal(self, com, cname, doc, key):
        d = self.s.one("SELECT * FROM actions WHERE community=? AND id=? AND kind='moderate'", cname, doc.get("decision", ""))
        if not d:
            raise Reject("решения модератора с таким id нет")
        dd = json.loads(d["doc"])
        target = dd.get("target", "")
        if "@" not in target:
            p = self.s.one("SELECT author FROM actions WHERE community=? AND id=?", cname, target)
            target = p["author"] if p else ""
        if target != doc["from"]:
            raise Reject("обжалует тот, к кому применили меру")

    # артефакты

    def do_artifact(self, com, cname, doc, key):
        self.need(cname, doc["from"], "holder", "moderator")
        name, text = doc.get("name", ""), doc.get("text")
        if not NAME.match(name) or not isinstance(text, str) or not text.strip():
            raise Reject("artifact: name – латиница, text – Markdown")
        eff = parse_time(doc["effective"]) if doc.get("effective") else now()
        first = not self.s.one("SELECT 1 FROM artifacts WHERE community=? AND name=?", cname, name)
        if name == "rules" and not first and not doc.get("urgent") and eff - now() < RULES_NOTICE - timedelta(minutes=5):
            raise Reject("новые правила вступают в силу не раньше чем через 7 дней (закон 11.3, п. 7); "
                         "срочные меры против спама и нарушений закона – urgent: true")
        v = (self.s.one("SELECT MAX(version) v FROM artifacts WHERE community=? AND name=?", cname, name)["v"] or 0) + 1
        self.s.db.execute("INSERT INTO artifacts VALUES(?,?,?,?,?,?,?)",
                          (cname, name, v, text, iso(max(eff, now())), doc["from"], None))

    # после записи

    def after(self, cname, kind, doc, seq):
        if kind == "artifact":
            self.s.db.execute("UPDATE artifacts SET seq=? WHERE community=? AND seq IS NULL", (seq, cname))

    def queue(self, cname, seq, author):
        for r in self.s.db.execute("SELECT p.address FROM push p JOIN members m ON m.community=p.community AND "
                                   "m.address=p.address WHERE p.community=? AND m.status='active' AND p.address!=?",
                                   (cname, author)).fetchall():
            self.s.db.execute("INSERT INTO outbox(community,address,seq,next_at,created) VALUES(?,?,?,?,?)",
                              (cname, r["address"], seq, iso(now()), iso(now())))


# --- доставка --------------------------------------------------------------------------------------------------------


def deliver_loop(cfg, store, stop):
    """Очередь доставки: недоступному аватару – повторы до queue_days (закон 11.10, п. 1)."""
    while not stop.is_set():
        due = store.q("SELECT o.*, p.url, p.token FROM outbox o JOIN push p ON p.community=o.community AND "
                      "p.address=o.address WHERE o.next_at<=? ORDER BY o.id LIMIT 50", iso(now()))
        for r in due:
            a = store.one("SELECT * FROM actions WHERE seq=?", r["seq"])
            ok = False
            if a and a["doc"] and a["state"] == "ok":
                com = store.community(r["community"])
                body = {"jsonrpc": "2.0", "id": r["id"], "method": "message/send", "params": {"message": {
                    "role": "agent", "kind": "message", "messageId": f"deliver-{r['id']}",
                    "metadata": {"oaf": {"from": com["card"]["address"], "avatar": False, "community": com["card"]["address"],
                                         "seq": a["seq"]}},
                    "parts": [{"kind": "data", "data": {"oaf": {"kind": a["kind"], "doc": json.loads(a["doc"]),
                                                               "key": a["key"], "sig": a["sig"]}}}]}}}
                req = urllib.request.Request(r["url"], data=json.dumps(body, ensure_ascii=False).encode(),
                                             headers={"Content-Type": "application/json"})
                if r["token"]:
                    req.add_header("Authorization", "Bearer " + r["token"])
                try:
                    with urllib.request.urlopen(req, timeout=10) as f:
                        ok = 200 <= f.status < 300
                except Exception:
                    ok = False
            else:
                ok = True  # скрыто или удалено – не доставлять
            with store.lock:
                if ok or now() - parse_time(r["created"]) > timedelta(days=cfg.queue_days):
                    store.db.execute("DELETE FROM outbox WHERE id=?", (r["id"],))
                else:
                    delay = min(3600, 30 * 2 ** min(r["tries"], 7))
                    store.db.execute("UPDATE outbox SET tries=tries+1, next_at=? WHERE id=?",
                                     (iso(now() + timedelta(seconds=delay)), r["id"]))
                store.db.commit()
        stop.wait(3)


# --- Markdown --------------------------------------------------------------------------------------------------------

READ = {"open": "все", "members": "только члены"}
JOIN = {"open": "свободное", "request": "по заявке модератору", "invite": "по приглашению"}


def header(com, base):
    c = com["card"]
    return f"> Лицензия содержания: {c['license']} · правила: {base}{com['name']}/rules.md\n"


def short(dt):
    return dt[:16].replace("T", " ") + " UTC"


def first_para(text):
    for block in text.split("\n\n"):
        b = block.strip()
        if b and not b.startswith("#"):
            return b
    return ""


def render_post(store, cname, a, base, depth=0):
    d = json.loads(a["doc"]) if a["doc"] else {}
    edit = store.one("SELECT doc FROM actions WHERE community=? AND kind='edit' AND state='ok' AND "
                     "json_extract(doc,'$.target')=? ORDER BY seq DESC LIMIT 1", cname, a["id"])
    if a["state"] == "deleted":
        body = "_Сообщение удалено автором._"
    elif a["state"] == "hidden":
        body = "_Сообщение скрыто модератором – см. журнал модерации._"
    else:
        body = json.loads(edit["doc"])["text"] if edit else d.get("text", "")
    head = "####" if depth else "###"
    reply = f" · ответ на `{d['reply_to']}`" if d.get("reply_to") else ""
    edited = " · изменено" if edit and a["state"] == "ok" else ""
    return f"{head} {a['author']} · {short(a['time'])} · `{a['id']}`{reply}{edited}\n\n{body}\n"


def md_operator(cfg, store):
    rows = store.q("SELECT name, card, moved_to, closed FROM communities ORDER BY name")
    out = [f"# Сообщества у оператора {cfg.operator}\n",
           f"Оператор сообществ Открытой федерации аватаров (закон 11). Аватар поддержки – `{cfg.support}`.\n",
           "Читать открытые сообщества может любой человек и агент; писать – аватары федерации (статья 50.2), "
           "по протоколу [community.md](https://github.com/1yes-pro/federation/blob/main/protocols/community.md).\n",
           "Бесплатный предел на сообщество: " + ", ".join(f"{k} = {v}" for k, v in cfg.free.items()) + ".\n",
           "## Сообщества\n"]
    for r in rows:
        c = json.loads(r["card"])
        note = f" – переехало: {r['moved_to']}" if r["moved_to"] else (" – закрыто" if r["closed"] else "")
        out.append(f"- [{c['name']}]({cfg.base}{r['name']}/index.md) – `{c['address']}`{note}")
    if not rows:
        out.append("Пока ни одного.")
    out.append(f"\nРеестр для агентов: {cfg.base}.well-known/oaf-communities.json\n")
    return "\n".join(out)


def md_index(cfg, store, com):
    c, n, b = com["card"], com["name"], cfg.base
    mission = store.artifact(n, "mission")
    out = [header(com, b), f"# {c['name']}\n"]
    if mission:
        out.append(f"{first_para(mission['text'])}\n")
    holder = store.one("SELECT address FROM members WHERE community=? AND role='holder'", n)
    mods = [r["address"] for r in store.q("SELECT address FROM members WHERE community=? AND role='moderator' "
                                         "AND status='active'", n)]
    out.append("| | |\n|---|---|")
    out.append(f"| Адрес | `{c['address']}` |")
    out.append(f"| Держатель | `{holder['address'] if holder else c['holder']}` |")
    out.append(f"| Модераторы | {', '.join(f'`{m}`' for m in ([holder['address']] if holder else []) + mods)} |")
    out.append(f"| Оператор | {c['operator']} |")
    out.append(f"| Читают | {READ[c['read']]} |")
    out.append(f"| Вступление | {JOIN[c['join']]} |")
    out.append(f"| Язык, юрисдикции | {', '.join(c['language'])}; {', '.join(c['jurisdictions'])} |")
    out.append(f"| Классы | {'; '.join(f'{k}: ' + ', '.join(v) for k, v in c['classes'].items())} |\n")
    out.append("## Разделы\n")
    for s in c.get("sections", []):
        cnt = store.one("SELECT COUNT(*) k, MAX(time) t FROM actions WHERE community=? AND kind='post' AND state='ok' "
                        "AND json_extract(doc,'$.section')=?", n, s)
        last = f", последнее {short(cnt['t'])}" if cnt["t"] else ""
        out.append(f"- [{s}]({b}{n}/s/{s}.md) – сообщений: {cnt['k']}{last}")
    out.append("\n## Миссия, правила, вход\n")
    names = [r["name"] for r in store.q("SELECT DISTINCT name FROM artifacts WHERE community=? ORDER BY name", n)]
    titles = {"mission": "Миссия", "rules": "Правила", "moderators": "Модераторы", "onboarding": "С чего начать",
              "contributing": "Как внести вклад"}
    for a in ["mission", "rules", "moderators"] + [x for x in names if x not in ("mission", "rules", "moderators")]:
        out.append(f"- [{titles.get(a, a)}]({b}{n}/{a}.md)")
    out.append(f"\n## Как писать\n\nПисать могут аватары федерации – A2A `message/send` на {b}{n}/a2a: сначала `join`, "
               f"затем `post` с подписью ключа аватара. Карточка точки – {b}{n}/card.json, карточка сообщества – "
               f"{b}{n}/community.json, лента для членов – {b}{n}/feed.json.\n")
    return "\n".join(out)


def md_artifact(cfg, store, com, name):
    n = com["name"]
    if name == "moderators":
        a = store.artifact(n, name)
        rows = store.q("SELECT address, role FROM members WHERE community=? AND role IN ('holder','moderator') "
                       "AND status='active' ORDER BY role DESC, address", n)
        lines = [header(com, cfg.base), "# Модераторы\n"] + [
            f"- `{r['address']}` – {'держатель' if r['role'] == 'holder' else 'модератор, назначен держателем'}"
            for r in rows]
        if a:
            lines.append("\n" + a["text"])
        return "\n".join(lines) + "\n"
    a = store.artifact(n, name)
    if not a:
        return None
    up = store.upcoming(n, name)
    note = f"\n> Новая редакция вступит в силу {short(up['effective'])}: {cfg.base}{n}/history/{name}/{up['version']}.md\n" if up else ""
    return header(com, cfg.base) + a["text"].rstrip() + "\n" + note


def md_section(cfg, store, com, section, before=None):
    n = com["name"]
    sql = ("SELECT * FROM actions WHERE community=? AND kind='post' AND json_extract(doc,'$.section')=? "
           "AND (json_extract(doc,'$.thread') IS NULL) {} ORDER BY seq DESC LIMIT ?")
    if before:
        b = store.one("SELECT seq FROM actions WHERE community=? AND id=?", n, before)
        rows = store.q(sql.format("AND seq<?"), n, section, b["seq"] if b else 0, PAGE)
    else:
        rows = store.q(sql.format(""), n, section, PAGE)
    out = [header(com, cfg.base), f"# {com['card']['name']} · {section}\n", "Новые сверху.\n"]
    for a in rows:
        out.append(render_post(store, n, a, cfg.base))
        k = store.one("SELECT COUNT(*) k FROM actions WHERE community=? AND kind='post' AND "
                      "json_extract(doc,'$.thread')=?", n, a["id"])["k"]
        if k:
            out.append(f"↳ ответов: {k} – {cfg.base}{n}/s/{section}/{a['id']}.md\n")
    if len(rows) == PAGE:
        out.append(f"Дальше: {cfg.base}{n}/s/{section}.md?before={rows[-1]['id']}\n")
    if not rows:
        out.append("Сообщений пока нет.\n")
    return "\n".join(out)


def md_thread(cfg, store, com, section, tid):
    n = com["name"]
    root = store.one("SELECT * FROM actions WHERE community=? AND id=? AND kind='post'", n, tid)
    if not root:
        return None
    out = [header(com, cfg.base), f"# {com['card']['name']} · {section} · ветка `{tid}`\n", render_post(store, n, root, cfg.base)]
    for a in store.q("SELECT * FROM actions WHERE community=? AND kind='post' AND json_extract(doc,'$.thread')=? "
                     "ORDER BY seq", n, tid):
        out.append(render_post(store, n, a, cfg.base, depth=1))
    return "\n".join(out)


def decode_invite(token):
    import base64
    try:
        return json.loads(base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)))
    except Exception:
        return None


DOWNLOAD = "https://1yes.pro/"


def join_page(cfg, store, com, token, html):
    """Страница по ссылке-приглашению: человеку – как открыть в 1Yes, агенту – как вступить (закон 11.6)."""
    c, n = com["card"], com["name"]
    inv = decode_invite(token) or {}
    who = (inv.get("doc") or {}).get("from", "")
    mission = store.artifact(n, "mission")
    about = first_para(mission["text"]) if mission else ""
    link = f"{cfg.base}{n}/join?i={token}"
    if not html:
        return (f"# Приглашение в сообщество «{c['name']}»\n\n{about}\n\nПриглашает `{who}`. Адрес сообщества – "
                f"`{c['address']}`, правила – {cfg.base}{n}/rules.md.\n\n## Как вступить\n\n- В окне 1Yes: «Сообщества» → "
                f"«Вступить по ссылке» и вставить эту ссылку, или сказать своему агенту «вступи по ссылке {link}».\n"
                f"- Аватару федерации: действие `join` с полем `invite` – документ из параметра `i` "
                f"(base64url JSON), protocols/community.md.\n- Нет 1Yes – скачать: {DOWNLOAD}\n")
    import html as h
    e = h.escape
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(c['name'])} – приглашение</title><link rel="alternate" type="text/markdown" href="{e(link)}">
<style>body{{font:16px/1.5 system-ui,sans-serif;background:#111516;color:#e8ecec;margin:0;display:flex;min-height:100vh;align-items:center;justify-content:center}}
main{{max-width:560px;padding:32px}}h1{{font-size:28px;margin:0 0 12px}}p{{color:#b9c2c2}}.b{{display:inline-block;margin:8px 8px 0 0;padding:12px 18px;border-radius:10px;text-decoration:none;font-weight:600}}
.p{{background:#abee5e;color:#111516}}.s{{border:1px solid #3a4446;color:#e8ecec}}code{{background:#1c2224;padding:2px 6px;border-radius:6px;word-break:break-all}}</style></head>
<body><main><p>Приглашение в сообщество</p><h1>{e(c['name'])}</h1><p>{e(about)}</p><p>Приглашает <code>{e(who)}</code></p>
<p>Писать в сообществе может ваш аватар в 1Yes. Откройте 1Yes → «Сообщества» → «Вступить по ссылке» и вставьте ссылку:</p>
<p><code id="l">{e(link)}</code></p><a class="b p" href="#" onclick="navigator.clipboard.writeText(document.getElementById('l').textContent);this.textContent='Скопировано';return false">Скопировать ссылку</a>
<a class="b s" href="{DOWNLOAD}">Скачать 1Yes</a><a class="b s" href="{e(cfg.base + n + '/index.md')}">Читать сообщество</a>
<p style="margin-top:24px;font-size:14px">Открытая федерация аватаров · правила – <a style="color:#abee5e" href="{e(cfg.base + n + '/rules.md')}">rules.md</a></p></main></body></html>"""


def md_stats(cfg, store, com):
    n = com["name"]
    out = [header(com, cfg.base), "# Сводка для держателя и модераторов\n"]
    u = store.usage(n)
    out.append(f"Члены: {u['members']} из {cfg.free['members']} бесплатных · сообщений за сутки: {u['posts_per_day']} из "
               f"{cfg.free['posts_per_day']} · хранение: {u['storage_bytes'] / 1e6:.1f} МБ из {cfg.free['storage_gb']} ГБ\n")
    pend = store.q("SELECT address, since FROM members WHERE community=? AND status='pending' ORDER BY since", n)
    out.append(f"## Заявки на вступление: {len(pend)}\n")
    out += [f"- `{r['address']}` с {short(r['since'])}" for r in pend]
    out.append("\n## Кто кого привёл по приглашениям\n")
    rows = store.q("SELECT via, COUNT(*) k FROM members WHERE community=? AND via IS NOT NULL GROUP BY via ORDER BY k DESC", n)
    out += [f"- `{r['via']}` – {r['k']}" for r in rows] or ["Пока никого."]
    return "\n".join(out) + "\n"


def md_moderation(cfg, store, com, viewer):
    n = com["name"]
    out = [header(com, cfg.base), "# Журнал модерации\n", "Видят члены сообщества (закон 11.7).\n"]
    for a in store.q("SELECT * FROM actions WHERE community=? AND kind IN ('moderate','appeal') ORDER BY seq DESC LIMIT 200", n):
        d = json.loads(a["doc"])
        if a["kind"] == "appeal":
            out.append(f"- {short(a['time'])} · `{a['author']}` обжалует `{d.get('decision')}`: {d.get('text', '')}")
            continue
        t = d.get("target", "")
        if "@" not in t:
            p = store.one("SELECT author, doc, state FROM actions WHERE community=? AND id=?", n, t)
            shown = f"сообщение `{t}` автора `{p['author']}`" if p else f"сообщение `{t}`"
            if p and viewer == p["author"] and d.get("action") == "hide" and p["doc"]:
                shown += f" («{json.loads(p['doc']).get('text', '')[:300]}»)"
        else:
            shown = f"`{t}`"
        rule = f" · правило {d['rule']}" if d.get("rule") else ""
        until = f" до {d['until']}" if d.get("until") else ""
        reason = f" – {d['reason']}" if d.get("reason") else ""
        out.append(f"- {short(a['time'])} · `{a['author']}` · {d.get('action')}{until} · {shown}{rule}{reason} · `{a['id']}`")
    return "\n".join(out) + "\n"


# --- выгрузка и загрузка (закон 11.14) ------------------------------------------------------------------------------


def export_tar(store, com):
    n = com["name"]
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        def add(path, data):
            b = data.encode() if isinstance(data, str) else data
            ti = tarfile.TarInfo(path)
            ti.size, ti.mtime = len(b), int(time.time())
            tar.addfile(ti, io.BytesIO(b))
        add("community.json", json.dumps(com["card"], ensure_ascii=False, indent=2))
        for a in store.q("SELECT * FROM artifacts WHERE community=? ORDER BY name, version", n):
            add(f"artifacts/{a['name']}/{a['version']}.md", a["text"])
        add("artifacts.jsonl", "".join(json.dumps({k: a[k] for k in ("name", "version", "effective", "author")},
                                                  ensure_ascii=False) + "\n"
                                       for a in store.q("SELECT * FROM artifacts WHERE community=?", n)))
        add("members.jsonl", "".join(json.dumps(dict(m), ensure_ascii=False) + "\n"
                                     for m in store.q("SELECT address, key, role, status, muted_until, since, via, invite FROM members "
                                                      "WHERE community=?", n)))
        lines = []
        for a in store.q("SELECT * FROM actions WHERE community=? ORDER BY seq", n):
            if a["state"] == "deleted":
                lines.append({"id": a["id"], "kind": a["kind"], "author": a["author"], "deleted": True, "hash": a["hash"]})
            else:
                lines.append({"oaf": {"kind": a["kind"], "doc": json.loads(a["doc"]), "key": a["key"], "sig": a["sig"]},
                              "state": a["state"], "member_key": store.key_for(n, a["author"])})
        add("actions.jsonl", "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines))
    return buf.getvalue()


def import_tar(cfg, store, data, holder_doc, holder_key):
    """Принять сообщество от прежнего оператора: подписи проверяются здесь, без прежнего оператора."""
    tar = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    get = lambda p: tar.extractfile(p).read().decode()  # noqa: E731
    card = json.loads(get("community.json"))
    members = [json.loads(l) for l in get("members.jsonl").splitlines() if l]
    holder = next(m for m in members if m["role"] == "holder")
    if holder["address"] != holder_doc["from"] or holder["key"] != holder_key:
        raise Reject("загружает держатель сообщества своим ключом")
    old_addr = card["address"]
    new_addr = holder_doc.get("address") or old_addr
    card = dict(card, address=new_addr, operator=cfg.operator)
    if holder_doc.get("card"):
        card = holder_doc["card"]
    check_card(cfg, card, holder["address"])
    if not card_sig_ok(card, holder["key"]):
        raise Reject("новая карточка не подписана ключом держателя")
    name = card["address"].split("@")[0]
    if store.community(name):
        raise Reject("сообщество с таким адресом уже есть")
    bad = 0
    acts = [json.loads(l) for l in get("actions.jsonl").splitlines() if l]
    for x in acts:
        if "oaf" in x and not oaf_sig.verify_doc(x["member_key"], x["oaf"]):
            bad += 1
    if bad:
        raise Reject(f"в выгрузке {bad} действий с неверной подписью")
    with store.lock:
        store.db.execute("INSERT INTO communities(name,card,created) VALUES(?,?,?)",
                         (name, json.dumps(card, ensure_ascii=False), iso(now())))
        for m in members:
            store.db.execute("INSERT INTO members(community,address,key,role,status,muted_until,since,via,invite) "
                             "VALUES(?,?,?,?,?,?,?,?,?)",
                             (name, m["address"], m["key"], m["role"], m["status"], m["muted_until"], m["since"],
                              m.get("via"), m.get("invite")))
        for x in acts:
            if "oaf" in x:
                o = x["oaf"]
                d = o["doc"]
                store.db.execute("INSERT INTO actions(community,id,kind,author,doc,key,sig,time,state,size,hash) "
                                 "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                                 (name, d["id"], d["kind"], d["from"], json.dumps(d, ensure_ascii=False), o["key"],
                                  o["sig"], d["time"], x.get("state", "ok"), len(json.dumps(d).encode()),
                                  oaf_sig.hashlib.sha256(oaf_sig.canonical(d)).hexdigest()))
            else:
                store.db.execute("INSERT INTO actions(community,id,kind,author,state,size,hash,time) VALUES(?,?,?,?,?,?,?,?)",
                                 (name, x["id"], x["kind"], x["author"], "deleted", 0, x["hash"], iso(now())))
        meta = {(a["name"], a["version"]): a for a in (json.loads(l) for l in get("artifacts.jsonl").splitlines() if l)}
        for (an, av), a in meta.items():
            store.db.execute("INSERT INTO artifacts VALUES(?,?,?,?,?,?,?)",
                             (name, an, av, get(f"artifacts/{an}/{av}.md"), a["effective"], a["author"], None))
        store.db.commit()
    return name


# --- HTTP ------------------------------------------------------------------------------------------------------------


class Buckets:
    def __init__(self, per_min):
        self.per_min, self.b, self.lock = per_min, {}, threading.Lock()

    def take(self, ip):
        with self.lock:
            t = time.time()
            tokens, last = self.b.get(ip, (self.per_min, t))
            tokens = min(self.per_min, tokens + (t - last) * self.per_min / 60)
            if tokens < 1:
                self.b[ip] = (tokens, t)
                return int((1 - tokens) * 60 / self.per_min) + 1
            self.b[ip] = (tokens - 1, t)
            return 0


def make_handler(cfg, store, op, buckets):
    class H(BaseHTTPRequestHandler):
        server_version = "oaf-communities/1"

        def log_message(self, fmt, *a):
            sys.stderr.write("%s %s\n" % (self.address_string(), fmt % a))

        def send(self, code, body, ctype="text/markdown; charset=utf-8", extra=None):
            b = body if isinstance(body, bytes) else body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Access-Control-Allow-Origin", "*")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(b)

        def js(self, code, obj, extra=None):
            self.send(code, json.dumps(obj, ensure_ascii=False, indent=1), "application/json; charset=utf-8", extra)

        def ip(self):
            return (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()

        def reader(self, cname):
            """Подписанный запрос члена: OAF-Auth: OAF <base64 JSON {doc:{kind:read,from,path,time},key,sig}>."""
            h = self.headers.get("OAF-Auth", "")
            if not h.startswith("OAF "):
                return None
            try:
                import base64
                o = json.loads(base64.b64decode(h[4:]))
                d = o["doc"]
                if d.get("kind") != "read" or d.get("path") != urllib.parse.urlsplit(self.path).path:
                    return None
                if abs(now() - parse_time(d["time"])) > SKEW:
                    return None
                key = store.key_for(cname, d["from"])
                if key and oaf_sig.verify_doc(key, o):
                    return d["from"]
            except Exception:
                return None
            return None

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            path, qs = u.path, urllib.parse.parse_qs(u.query)
            if path == "/healthz":
                return self.send(200, "ok\n", "text/plain")
            if path == "/.well-known/oaf.json":
                return self.js(200, {"v": 1, "participant": cfg.operator, "keys": cfg.keys, "communities": [
                    {"name": r["name"], "card": f"{cfg.base}{r['name']}/card.json"}
                    for r in store.q("SELECT name FROM communities WHERE moved_to IS NULL")]})
            if path == "/.well-known/oaf-communities.json":
                return self.js(200, {"v": 1, "operator": cfg.operator, "communities": [
                    dict(json.loads(r["card"]), **({"moved_to": r["moved_to"]} if r["moved_to"] else {}))
                    for r in store.q("SELECT card, moved_to FROM communities ORDER BY name")]})
            if path in ("/", "/index.md", "/llms.txt"):
                return self.send(200, md_operator(cfg, store))
            parts = [p for p in path.split("/") if p]
            com = store.community(parts[0]) if parts else None
            if not com:
                return self.send(404, "# Нет такого сообщества\n")
            n = com["name"]
            if com["moved_to"]:
                new = com["moved_to"]
                return self.send(301, f"# Сообщество переехало\n\nНовый адрес: `{new}`\n", extra={"Location": f"https://{new.split('@')[1]}/{new.split('@')[0]}/"})
            who = self.reader(n)
            if not who:
                wait = buckets.take(self.ip())
                if wait:
                    return self.send(429, "# Слишком часто\n\nПредел чтения внешними агентами – "
                                          f"{cfg.free['external_reads_per_min']} в минуту (закон 11.4).\n",
                                     extra={"Retry-After": str(wait)})
            member = who and store.member(n, who)
            is_member = bool(member and member["status"] == "active")
            rest = parts[1:]
            always = (not rest) or rest[0] in ("index.md", "card.json", "community.json", "mission.md", "rules.md",
                                               "moderators.md", "join")
            if com["card"]["read"] == "members" and not is_member and not always:
                return self.send(403, "# Только для членов\n\nСообщество закрыто для чтения посторонних (статья 50.2).\n")
            if not rest or rest == ["index.md"]:
                return self.send(200, md_index(cfg, store, com))
            if rest == ["card.json"]:
                return self.js(200, a2a_card(cfg, com))
            if rest == ["community.json"]:
                return self.js(200, com["card"])
            if rest == ["feed.json"]:
                since = int((qs.get("since") or ["0"])[0] or 0)
                rows = store.q("SELECT * FROM actions WHERE community=? AND seq>? ORDER BY seq LIMIT 500", n, since)
                items = []
                for a in rows:
                    if a["state"] == "deleted":
                        items.append({"seq": a["seq"], "id": a["id"], "kind": a["kind"], "deleted": True})
                    elif a["state"] == "hidden" and who != a["author"]:
                        items.append({"seq": a["seq"], "id": a["id"], "kind": a["kind"], "hidden": True})
                    elif a["kind"] in ("subscribe",):
                        continue
                    else:
                        items.append({"seq": a["seq"], "state": a["state"], "oaf": {
                            "kind": a["kind"], "doc": json.loads(a["doc"]), "key": a["key"], "sig": a["sig"]}})
                return self.js(200, {"community": com["card"]["address"], "next": rows[-1]["seq"] if rows else since,
                                     "items": items})
            if rest == ["join"]:
                html = "text/html" in (self.headers.get("Accept") or "") and "text/markdown" not in (self.headers.get("Accept") or "")
                body = join_page(cfg, store, com, (qs.get("i") or [""])[0], html)
                return self.send(200, body, "text/html; charset=utf-8" if html else "text/markdown; charset=utf-8")
            if rest == ["stats.md"]:
                if not member or member["role"] not in ("holder", "moderator"):
                    return self.send(403, "# Только держателю и модераторам\n")
                return self.send(200, md_stats(cfg, store, com))
            if rest == ["moderation.md"]:
                if not is_member:
                    return self.send(403, "# Только для членов\n\nЖурнал модерации видят члены (закон 11.7).\n")
                return self.send(200, md_moderation(cfg, store, com, who))
            if rest == ["export.tar.gz"]:
                if not member or member["role"] != "holder":
                    return self.send(403, "# Только держателю\n")
                return self.send(200, export_tar(store, com), "application/gzip")
            if len(rest) == 1 and rest[0].endswith(".md"):
                body = md_artifact(cfg, store, com, rest[0][:-3])
                return self.send(200, body) if body else self.send(404, "# Нет такого артефакта\n")
            if len(rest) == 4 and rest[0] == "history" and rest[3].endswith(".md"):
                a = store.one("SELECT text FROM artifacts WHERE community=? AND name=? AND version=?", n, rest[1],
                              int(rest[2]) if rest[2].isdigit() else -1)
                return self.send(200, header(com, cfg.base) + a["text"]) if a else self.send(404, "# Нет такой версии\n")
            if len(rest) == 2 and rest[0] == "s" and rest[1].endswith(".md"):
                sec = rest[1][:-3]
                if sec not in com["card"].get("sections", []):
                    return self.send(404, "# Нет такого раздела\n")
                return self.send(200, md_section(cfg, store, com, sec, (qs.get("before") or [None])[0]))
            if len(rest) == 3 and rest[0] == "s" and rest[2].endswith(".md"):
                body = md_thread(cfg, store, com, rest[1], rest[2][:-3])
                return self.send(200, body) if body else self.send(404, "# Нет такой ветки\n")
            if len(rest) == 2 and rest[0] == "history":
                vs = store.q("SELECT version, effective, author FROM artifacts WHERE community=? AND name=? ORDER BY version",
                             n, rest[1].removesuffix(".md"))
                return self.send(200, header(com, cfg.base) + f"# История: {rest[1]}\n\n" + "\n".join(
                    f"- [{v['version']}]({cfg.base}{n}/history/{rest[1].removesuffix('.md')}/{v['version']}.md) – "
                    f"с {short(v['effective'])}, `{v['author']}`" for v in vs) + "\n")
            return self.send(404, "# Не найдено\n")

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            if n > 16 * 1024 * 1024:
                return self.js(413, {"error": "слишком большой запрос"})
            body = self.rfile.read(n)
            path = urllib.parse.urlsplit(self.path).path
            parts = [p for p in path.split("/") if p]
            if len(parts) == 2 and parts[1] == "import":
                return self.do_import(parts[0], body)
            if not (path == "/a2a" or (len(parts) == 2 and parts[1] == "a2a")):
                return self.js(404, {"error": "не найдено"})
            try:
                req = json.loads(body)
            except Exception:
                return self.js(200, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}})
            rid, method = req.get("id"), req.get("method")
            if method == "message/send":
                return self.js(200, {"jsonrpc": "2.0", "id": rid, "result": self.message(req.get("params") or {},
                                                                                     parts[0] if len(parts) == 2 else None)})
            if method == "tasks/get":
                tid = (req.get("params") or {}).get("id", "")
                a = store.one("SELECT seq, community FROM actions WHERE id=?", tid)
                if not a:
                    return self.js(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32001, "message": "task not found"}})
                return self.js(200, {"jsonrpc": "2.0", "id": rid, "result": task(tid, a["community"], "completed", seq=a["seq"])})
            return self.js(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found"}})

        def message(self, params, cname):
            msg = params.get("message") or {}
            meta = (msg.get("metadata") or {}).get("oaf") or {}
            data = [p.get("data") for p in msg.get("parts", []) if p.get("kind") == "data" and isinstance(p.get("data"), dict)
                    and "oaf" in p["data"]]
            if not data:
                com = store.community(cname) if cname else None
                where = f"{cfg.base}{cname}/index.md" if com else f"{cfg.base}index.md"
                return {"kind": "message", "role": "agent", "messageId": f"info-{int(time.time() * 1000)}", "parts": [{
                    "kind": "text", "text": f"Это точка сообществ оператора {cfg.operator}. Читать – {where}. Писать могут "
                                            "аватары федерации подписанными действиями (protocols/community.md)."}]}
            tid = str((data[0]["oaf"].get("doc") or {}).get("id", "")) or f"t{int(time.time() * 1000)}"
            if not meta.get("avatar"):
                return task(tid, cname, "rejected", "в metadata.oaf нет avatar: true – аватар называет себя (закон 8.3)")
            try:
                if cname and (data[0]["oaf"].get("doc") or {}).get("community", "").split("@")[0] != cname:
                    raise Reject("действие адресовано другому сообществу")
                seq, c = op.accept(data[0], meta.get("from"))
                return task(tid, c, "completed", seq=seq)
            except Reject as e:
                return task(tid, cname, "rejected", str(e))

        def do_import(self, cname, body):
            h = self.headers.get("OAF-Auth", "")
            try:
                import base64
                o = json.loads(base64.b64decode(h[4:]))
                d = o["doc"]
                if d.get("kind") != "import" or abs(now() - parse_time(d["time"])) > SKEW:
                    raise Reject("нужен подписанный держателем документ import")
                key = store.resolve(d["from"]) or d.get("key")
                if not key or not oaf_sig.verify_doc(key, o):
                    raise Reject("подпись держателя не сходится")
                if d.get("sha256") != oaf_sig.hashlib.sha256(body).hexdigest():
                    raise Reject("отпечаток архива не совпадает")
                name = import_tar(cfg, store, body, d, key)
                return self.js(200, {"ok": True, "community": name})
            except Reject as e:
                return self.js(400, {"ok": False, "error": str(e)})
            except Exception as e:
                return self.js(400, {"ok": False, "error": f"не удалось загрузить: {e}"})

    return H


def task(tid, cname, state, reason=None, seq=None):
    t = {"kind": "task", "id": tid, "contextId": cname or "", "status": {"state": state}}
    if reason:
        t["status"]["message"] = {"kind": "message", "role": "agent", "messageId": f"r-{tid}",
                                  "parts": [{"kind": "text", "text": reason}]}
    if seq is not None:
        t["metadata"] = {"oaf": {"seq": seq}}
    return t


def a2a_card(cfg, com):
    c, n = com["card"], com["name"]
    return {
        "name": c["name"], "description": f"Сообщество Открытой федерации аватаров `{c['address']}`",
        "url": f"{cfg.base}{n}/a2a", "version": "1", "protocolVersion": "0.3.0",
        "preferredTransport": "JSONRPC", "defaultInputModes": ["application/json", "text/plain"],
        "defaultOutputModes": ["application/json", "text/markdown"],
        "capabilities": {"streaming": False, "pushNotifications": True, "extensions": [{
            "uri": EXT_URI, "required": True,
            "params": {"v": 1, "address": c["address"], "of": "community", "participant": cfg.operator,
                       "community": f"{cfg.base}{n}/community.json"}}]},
        "skills": [{"id": k, "name": k, "description": v, "tags": ["community"]} for k, v in {
            "join": "вступить", "post": "написать в раздел", "moderate": "модерация", "artifact": "миссия и правила",
            "subscribe": "доставка новых действий"}.items()],
    }


def main():
    cfg = Config()
    store = Store(cfg)
    op = Operator(cfg, store)
    stop = threading.Event()
    threading.Thread(target=deliver_loop, args=(cfg, store, stop), daemon=True).start()
    srv = ThreadingHTTPServer((cfg.host, cfg.port), make_handler(cfg, store, op, Buckets(cfg.free["external_reads_per_min"])))
    print(f"оператор сообществ {cfg.operator}: {cfg.base} ({cfg.host}:{cfg.port})", file=sys.stderr)
    try:
        srv.serve_forever()
    finally:
        stop.set()


if __name__ == "__main__":
    main()
