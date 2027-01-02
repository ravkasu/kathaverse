// Opens this locked site in the browser after the passcode. Made by lock_site.py.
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
