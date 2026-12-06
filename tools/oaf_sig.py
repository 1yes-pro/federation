#!/usr/bin/env python3
"""Подпись документов федерации (protocols/signing.md) без внешних зависимостей.

Документ – JSON в каноническом виде (RFC 8785), подпись – SSHSIG, пространство имён `oaf`, SHA-512, ключ Ed25519.
Рядом с документом – {"key": "SHA256:…", "sig": "<SSHSIG в base64>"}: base64 – тело блока
`-----BEGIN SSH SIGNATURE-----` без строк обрамления.

Проверка – на чистом Python (RFC 8032), чтобы оператору не нужен был ssh-keygen. Подпись – через ssh-keygen: ключ
аватара остаётся там, где живёт аватар (закон 2.4).
"""
import base64
import hashlib
import json
import struct
import subprocess

NAMESPACE = "oaf"

# --- канонический JSON --------------------------------------------------------------------------------------------


def canonical(doc):
    """RFC 8785 для документов федерации: строки, целые, bool, null, объекты, массивы; дробных чисел нет
    (деньги – строками, protocols/README.md)."""
    def check(x):
        if isinstance(x, float):
            raise ValueError("дробные числа в подписываемом документе запрещены – деньги и ставки строками")
        if isinstance(x, dict):
            for v in x.values():
                check(v)
        elif isinstance(x, list):
            for v in x:
                check(v)
    check(doc)
    # Ключи – латиница: порядок UTF-16 совпадает с порядком кодовых точек
    return json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


# --- ключи ---------------------------------------------------------------------------------------------------------


def _string(b):
    return struct.pack(">I", len(b)) + b


def _read(buf, i):
    n = struct.unpack(">I", buf[i:i + 4])[0]
    return buf[i + 4:i + 4 + n], i + 4 + n


def key_blob(openssh):
    """`ssh-ed25519 AAAA… [комментарий]` → двоичный блок ключа."""
    parts = openssh.strip().split()
    if len(parts) < 2 or parts[0] != "ssh-ed25519":
        raise ValueError("нужен ключ ssh-ed25519")
    blob = base64.b64decode(parts[1])
    t, i = _read(blob, 0)
    pk, _ = _read(blob, i)
    if t != b"ssh-ed25519" or len(pk) != 32:
        raise ValueError("неверный ключ ssh-ed25519")
    return blob


def fingerprint(openssh):
    """Отпечаток как у ssh-keygen -l: SHA256:<base64 без =>."""
    return "SHA256:" + base64.b64encode(hashlib.sha256(key_blob(openssh)).digest()).decode().rstrip("=")


def raw_key(openssh):
    blob = key_blob(openssh)
    _, i = _read(blob, 0)
    pk, _ = _read(blob, i)
    return pk


# --- Ed25519 (RFC 8032), только проверка ----------------------------------------------------------------------------

_P = 2 ** 255 - 19
_Q = 2 ** 252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _inv(x):
    return pow(x, _P - 2, _P)


def _xrecover(y, sign):
    xx = (y * y - 1) * _inv(_D * y * y + 1) % _P
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P:
        x = x * _I % _P
    if (x * x - xx) % _P:
        return None
    if x == 0 and sign:
        return None
    if x & 1 != sign:
        x = _P - x
    return x


def _decode(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    if y >= _P:
        return None
    x = _xrecover(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % _P)


def _add(a, b):
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    A = (y1 - x1) * (y2 - x2) % _P
    B = (y1 + x1) * (y2 + x2) % _P
    C = 2 * t1 * t2 * _D % _P
    Dd = 2 * z1 * z2 % _P
    E, F, G, H = B - A, Dd - C, Dd + C, B + A
    return (E * F % _P, G * H % _P, F * G % _P, E * H % _P)


def _mul(s, pt):
    r = (0, 1, 1, 0)
    while s:
        if s & 1:
            r = _add(r, pt)
        pt = _add(pt, pt)
        s >>= 1
    return r


_BY = 4 * _inv(5) % _P
_B = (_xrecover(_BY, 0), _BY, 1, _xrecover(_BY, 0) * _BY % _P)


def _eq(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % _P == 0 and (a[1] * b[2] - b[1] * a[2]) % _P == 0


def ed25519_verify(pk, msg, sig):
    if len(sig) != 64:
        return False
    A, R = _decode(pk), _decode(sig[:32])
    if A is None or R is None:
        return False
    S = int.from_bytes(sig[32:], "little")
    if S >= _Q:
        return False
    h = int.from_bytes(hashlib.sha512(sig[:32] + pk + msg).digest(), "little") % _Q
    return _eq(_mul(S, _B), _add(R, _mul(h, A)))


# --- SSHSIG ---------------------------------------------------------------------------------------------------------


def verify(openssh_key, data, sig_b64, namespace=NAMESPACE):
    """Проверить SSHSIG над data ключом openssh_key. Возвращает True/False, исключений не бросает."""
    try:
        blob = base64.b64decode(sig_b64)
        if blob[:6] != b"SSHSIG" or struct.unpack(">I", blob[6:10])[0] != 1:
            return False
        i = 10
        pub, i = _read(blob, i)
        ns, i = _read(blob, i)
        reserved, i = _read(blob, i)
        halg, i = _read(blob, i)
        sigblob, i = _read(blob, i)
        if pub != key_blob(openssh_key) or ns != namespace.encode() or halg not in (b"sha512", b"sha256"):
            return False
        t, j = _read(sigblob, 0)
        raw, _ = _read(sigblob, j)
        if t != b"ssh-ed25519":
            return False
        h = hashlib.sha512(data).digest() if halg == b"sha512" else hashlib.sha256(data).digest()
        signed = b"SSHSIG" + _string(ns) + _string(reserved) + _string(halg) + _string(h)
        return ed25519_verify(raw_key(openssh_key), signed, raw)
    except Exception:
        return False


def sign(key_path, data, namespace=NAMESPACE):
    """Подписать data ключом из файла (ssh-keygen -Y sign). Возвращает base64 тела SSHSIG."""
    out = subprocess.run(["ssh-keygen", "-Y", "sign", "-q", "-f", str(key_path), "-n", namespace],
                         input=data, capture_output=True, check=True).stdout.decode()
    body = [l for l in out.splitlines() if l and not l.startswith("-----")]
    return "".join(body)


def sign_doc(key_path, pub, doc):
    """Документ федерации с подписью: {"doc", "key", "sig"}."""
    return {"doc": doc, "key": fingerprint(pub), "sig": sign(key_path, canonical(doc))}


def verify_doc(pub, signed):
    return signed.get("key") == fingerprint(pub) and verify(pub, canonical(signed.get("doc")), signed.get("sig", ""))
