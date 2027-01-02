#!/usr/bin/env python3
"""Lock a whole static website so it opens only with the review passcode, and turn it back.

  python3 lock_site.py lock   <site folder> [--open NAME ...]      # safe to run again; needs no passcode
  python3 lock_site.py unlock <site folder> --pass-file FILE       # puts the normal files back

lock: every file X becomes X.enc (really encrypted). Each page address keeps a small passcode page, and sw.js
decrypts in the visitor's browser once the passcode was typed. Files whose content did not change keep their old
X.enc, so daily publishing stays small. To edit a locked site: unlock, edit, lock, commit.
Left alone: dot files, README.md, every folder named review (it has its own lock, same passcode), and --open names.

How: each file has its own AES-256-GCM key, wrapped with the public key in KEYS. Only the private key can unwrap
it, and that one is itself locked with a key made from the passcode (PBKDF2-SHA256). So publishing jobs can lock
without knowing the passcode, and nothing in this file is secret. File: sha256 | wrapped key (256) | iv (12) | data.
Needs: pip install cryptography.
"""
import argparse, base64, hashlib, json, os, pathlib

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEYS = {"pub": "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAr2/QCEc8DZDcrMwC2KFmHCkGk3p9BUVxM/ySk9i4/NhCGrEEG1Yhwz7Df2JQzR0rxrKVZzEg6NuUk4CJK/VHElIoiepYBA5FMvUwDFVS1KRTyzsnsyd+TTtfKS6xKEpmJo8s3CNKM6AfUTIxRghwWeA1SSmbW6Phwt8SMm3NjkKaQfpJM1KHbUEwFfsuVQ4J1NF41bvNuX+axo2+GP1E66JrCSvCAN0niUCfBX7pL7ZGdGCbmXtNfAlE30YmBWiSeyqvrxHl0hmSN6DhCy67hCJqKwNCHopPEIBtk3Jd44bQpOYtE318Wp2oyNJ/pq1RiLuNILtd3nn+IMHIiaWm5wIDAQAB",
        "priv": "pEE7v9fCUx5JQtGIOND4HSKb3OutO8XQO8ouZgCPuK8d1qcdso5T8ujM6KDvIoF1OZPCRPZLR4iqL114fYX2kmWNhBgl9TNAKOZBS6/Tp8D8R5ND/QN1hf1VW9yq6mIJ0+qikuE6C+FMCxJkg70FtpG/cj63tZIEg6Jz0SKrwLrQeRrlVctZrcvE5pmiAdOetJiBk7ssBRdbXePP6ZYovB+Z5iPrm2+H+m7x2bQDM7H+UOkmJwUGSczqmkrrzEP5uHqhTBGi47M7PEigUhGnQfqoVF0n8vsUoTvnYr1EsT9O9uIFYX5YrhRMcyo5M2ff36Ik0NPjUwEqc/Jrf3PgMNjp2qiL4fd6hpjh6q2ST8nK1YsoHH0O8/oFeZx3xUumtHYLE3tTEvmnthbroyJEXNFRujQKnTz7PmqvBjZLGeuKrRebS7jI22/xhxS61uEYq3idALQbNOjtaydoCL8WoBdkdJWMnMo3BbMJX3BlVir+nK96IZGgIfe0p3jztoiZYGO5Jd3HNn0Ub1tD100FHaEXYSP77wB6oGGd/oX8fCYDFbFgrJ3HLsWgIlngQLFLJHM4FhBnKCPboIHdqTtwXukIqZmCqt1ap+MBEc+f1Anoy91xN7lQlt3UAvY9l81I2ony7/lAJPoMcl0+NL43jSbCdpGQu9RWlX8pTlI5ETPNrPx3pSkzIqIwCV1Voydkj81Lzfu1IgMCdRqsoWwCS4zmCtspfrIHjGPR899r5HfJ8EKWM3tPTZ3grwwe//Ju+fGlGXs7YcqjHWlmSn2OoKwa72YSwXE/assbRjTEJ2bkzmwZqxrinOiWKeUvJ4xH8JN7olepOM9fACCC/U7tDrZ1fqQcixFBrbw8P30Si77D0A2asjH2g0ETAUZLB6tWPdBCnaCWnitwJknKUprrdCZA/Dq4Xu6cyMDCzR0CunmFTzPmoYtcP2kcxBn6Hi0nZtydAJcQWvThil5lHmZEBC0gshIkj/ocBMTO7lH9e2f6c+LG3uMG92WIpdGWzZwwo0BeHGJn2Xqx73gDSOkXxeoxwgVPuke94/rY/CfEGYVqJ8Fog8c/1Z2MMh5kYbmt5vQ5zm/ufg2oNQfEx+gKODdnqMu3/YRea20y/o7ooqloWHvZZsMtA4ftzuJVH3C8AjzEUPLPdAZVaVR7hhTIXzAToxB3XVFPq7qSzaDCR5hwWcZ3SsJbe5MaWfXfiCJ9keqExMIhQaaWLHbD/eQ3HwrMZuQNPh+Qmp4rmaFL2BnBy4C5O9iChpu5jSBffFNgvtct+FyRGbY4dOzlaQNp03vX16Om7bfBv9YSl3Rwatk33REXifK69Jw/pprujN31XMe5AWmtnpmW730UvyzlLA2mBx1KScziPTg9facdJO+DttV44/yFY09jFzhRBmw/Fy4akvm3dUWaIw0gaW9BqjTkx1IxUBmT5xRGfChO8oEP7O6ElWwDV23VDfqA4dTjoJHYzPAPVLF5CeAx8T/B+U4gxgY95fR4gqBVgaAd+KWV+fzCENGmJlaa6QRuHIcgcje1Yh0ZS8uuxtJIgNG1o9cD2Tz5QyQyTTWfQ7bsFbv954sWaULsoPTm095HInpoCsCJdGXQWfptF5V2YW6HcuonQembVjP8pjJOwqrRDx+OW2Mtl8XuYiM++ZiuAw=="}
OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
OWN = {"sw.js", "lock.json"}

SW = r"""// Opens this locked site in the browser after the passcode. Made by lock_site.py.
const TYPES = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json',
  svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', avif: 'image/avif', gif: 'image/gif',
  ico: 'image/x-icon', mp4: 'video/mp4', webm: 'video/webm', mp3: 'audio/mpeg', woff2: 'font/woff2', woff: 'font/woff', xml: 'text/xml', txt: 'text/plain' };
const ROOT = new URL('./', self.location).pathname;
let key = null;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
function savedKey() {
  return new Promise((done) => {
    const r = indexedDB.open('site-lock', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('k');
    r.onerror = () => done(null);
    r.onsuccess = () => { const g = r.result.transaction('k').objectStore('k').get('key'); g.onsuccess = () => { done(g.result || null); r.result.close(); }; g.onerror = () => done(null); };
  });
}
async function answer(req, path) {
  key = key || await savedKey();
  if (!key) return fetch(req);
  const r = await fetch(path + '.enc', { cache: 'no-cache' });
  if (!r.ok) return fetch(req);
  let data;
  try {
    const b = new Uint8Array(await r.arrayBuffer());
    const raw = await crypto.subtle.decrypt({ name: 'RSA-OAEP' }, key, b.slice(32, 288));
    const k = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
    data = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.slice(288, 300) }, k, b.slice(300));
  } catch (e) { return fetch(req); }
  const head = { 'content-type': TYPES[path.split('.').pop().toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store', 'accept-ranges': 'bytes' };
  const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') || ''), n = data.byteLength;   // iPhone video asks for parts
  if (m && (m[1] || m[2])) {
    const from = m[1] ? +m[1] : Math.max(0, n - m[2]), to = m[1] && m[2] ? Math.min(+m[2], n - 1) : n - 1;
    if (from > to) return new Response(null, { status: 416, headers: { 'content-range': 'bytes */' + n } });
    return new Response(data.slice(from, to + 1), { status: 206, headers: { ...head, 'content-range': `bytes ${from}-${to}/${n}`, 'content-length': String(to - from + 1) } });
  }
  return new Response(data, { headers: head });
}
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== self.location.origin || !u.pathname.startsWith(ROOT)) return;
  const rest = u.pathname.slice(ROOT.length);
  if (/(^|\/)review\//.test(rest) || rest === 'sw.js' || rest === 'lock.json' || rest.endsWith('.enc')) return;
  e.respondWith(answer(e.request, u.pathname.endsWith('/') ? u.pathname + 'index.html' : u.pathname));
});
"""

GATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Private website</title>
<style>
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:20px;background:#101322;color:#f6f7ff;font:17px/1.5 system-ui,-apple-system,sans-serif}
form{width:100%;max-width:400px}h1{font-size:28px;line-height:1.2;margin:0 0 18px}label{display:block;font-weight:700;margin-bottom:8px}
div{display:flex;gap:10px}input,button{font:inherit;border-radius:10px;padding:12px 14px}
input{flex:1;min-width:0;border:1px solid #8f97bd;background:#1b2038;color:inherit}
button{border:0;background:#ffc440;color:#1c1200;font-weight:700;cursor:pointer}:focus-visible{outline:3px solid #ffc440;outline-offset:2px}
p{color:#b9bfdc;font-size:15px;margin:12px 0 0}
</style></head><body>
<form id="f" hidden><h1>This website is private</h1><label for="pass">Passcode</label>
<div><input id="pass" autocomplete="current-password" autocapitalize="none" spellcheck="false" required><button>Open</button></div>
<p id="msg" role="status">You type the passcode once on each phone or computer.</p></form>
<script>
const ROOT = '@@ROOT@@', STORE = 'review-key-v1', $ = (i) => document.getElementById(i);
const un = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
async function derive(p) {
  const e = new TextEncoder(), b = await crypto.subtle.importKey('raw', e.encode(p.trim().toLowerCase()), 'PBKDF2', false, ['deriveBits']);
  return crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: e.encode('ravkasu-review-v1'), iterations: 600000 }, b, 256);
}
async function enter(raw) {
  const l = un((await (await fetch(ROOT + 'lock.json', { cache: 'no-store' })).json()).key);
  const a = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
  const pk = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: l.slice(0, 12) }, a, l.slice(12));
  const key = await crypto.subtle.importKey('pkcs8', pk, { name: 'RSA-OAEP', hash: 'SHA-256' }, false, ['decrypt']);
  localStorage.setItem(STORE, btoa(String.fromCharCode(...new Uint8Array(raw))));
  if (!('serviceWorker' in navigator)) throw new Error('browser');
  await new Promise((ok, no) => {
    const r = indexedDB.open('site-lock', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('k'); r.onerror = () => no(new Error('browser'));
    r.onsuccess = () => { const t = r.result.transaction('k', 'readwrite'); t.objectStore('k').put(key, 'key'); t.oncomplete = () => { r.result.close(); ok(); }; t.onerror = () => no(new Error('browser')); };
  });
  const reg = await navigator.serviceWorker.register(ROOT + 'sw.js');
  await new Promise((ok) => { const w = reg.active || reg.waiting || reg.installing; if (w.state === 'activated') return ok(); w.addEventListener('statechange', () => w.state === 'activated' && ok()); });
  const me = 'gate:' + new URL(ROOT, location).pathname, [n, t] = (sessionStorage.getItem(me) || '0,0').split(',').map(Number);
  const tries = Date.now() - t < 15000 ? n + 1 : 1;   // never reload for ever
  if (tries > 3) { sessionStorage.removeItem(me); throw new Error('browser'); }
  sessionStorage.setItem(me, tries + ',' + Date.now()); location.reload();
}
function say(e) {
  $('f').hidden = false;
  $('msg').textContent = e.name === 'OperationError' ? 'That passcode is not right. Try again.'
    : e.message === 'browser' ? 'This window cannot open the site. Please open the link in Safari or Chrome, not in a private window.'
    : 'The page did not load fully. Check your internet and try again.';
}
$('f').addEventListener('submit', async (ev) => { ev.preventDefault(); $('msg').textContent = 'Opening…'; try { await enter(await derive($('pass').value)); } catch (e) { say(e); } });
(async () => {
  const s = localStorage.getItem(STORE);
  if (s) try { return await enter(un(s)); } catch (e) { if (e.name !== 'OperationError') return say(e); }
  $('f').hidden = false;
})();
</script></body></html>
"""


def site_files(root, keep_open):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if (p.is_file() and not any(x.startswith(".") or x == "review" for x in rel.parts)
                and rel.as_posix() not in OWN | {"README.md", "CNAME"}
                and not {rel.parts[0], rel.as_posix()} & set(keep_open)):
            yield p, rel


def is_gate(data):
    return b"<title>Private website</title>" in data[:400]


def lock(root, keep_open=()):
    """Lock every file in root. Returns how many files are locked now."""
    root = pathlib.Path(root)
    pub = serialization.load_der_public_key(base64.b64decode(KEYS["pub"]))
    done = 0
    for p, rel in list(site_files(root, keep_open)):
        if p.suffix == ".enc":
            continue
        enc, data = p.with_name(p.name + ".enc"), p.read_bytes()
        depth = "../" * (len(rel.parts) - 1)
        if not (p.suffix == ".html" and is_gate(data)):
            digest = hashlib.sha256(data).digest()
            if not (enc.exists() and enc.read_bytes()[:32] == digest):
                key, iv = os.urandom(32), os.urandom(12)
                enc.write_bytes(digest + pub.encrypt(key, OAEP) + iv + AESGCM(key).encrypt(iv, data, None))
        if p.suffix == ".html":
            p.write_text(GATE.replace("@@ROOT@@", depth or "./"), encoding="utf-8")
        else:
            p.unlink()
        done += 1
    (root / "sw.js").write_text(SW, encoding="utf-8")
    names = [r.as_posix() for _, r in site_files(root, keep_open)]
    (root / "lock.json").write_text(json.dumps({"key": KEYS["priv"], "watch_pages": sum(n.startswith("watch/") and n.endswith(".html") for n in names)}) + "\n")
    return done


def private_key(passcode):
    box = AESGCM(hashlib.pbkdf2_hmac("sha256", passcode.strip().lower().encode(), b"ravkasu-review-v1", 600000, 32))
    blob = base64.b64decode(KEYS["priv"])
    return serialization.load_der_private_key(box.decrypt(blob[:12], blob[12:], None), None)


def unlock(root, passcode):
    root, key, done = pathlib.Path(root), private_key(passcode), 0
    for p in sorted(root.rglob("*.enc")):
        if {".git", "review"} & set(p.relative_to(root).parts):
            continue
        b = p.read_bytes()
        data = AESGCM(key.decrypt(b[32:288], OAEP)).decrypt(b[288:300], b[300:], None)
        p.with_suffix("").write_bytes(data)
        p.unlink()
        done += 1
    for n in OWN:
        (root / n).unlink(missing_ok=True)
    return done


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("lock", "unlock"))
    ap.add_argument("site")
    ap.add_argument("--open", nargs="*", default=[])
    ap.add_argument("--pass-file")
    a = ap.parse_args()
    n = lock(a.site, a.open) if a.do == "lock" else unlock(a.site, open(a.pass_file).read())
    print(f"{a.do}ed {n} files in {a.site}")
