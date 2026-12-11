/* Service Worker: haelt das ganze Spiel auf dem Geraet. Wird von tools/patch.py erzeugt, nicht direkt aendern. */
const V = 'party-games-8e8fa9a';
const CORE = ['index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'favicon-32.png', 'outfit.woff2', 'outfit-ext.woff2'];

// Alles auf einmal laden (am HTTP-Cache vorbei). Fehlt eine Datei, bleibt die alte Version aktiv.
self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(CORE.map(u => new Request(u, { cache: 'reload' })))));
});
// Neue Version erst uebernehmen, wenn der Spieler auf "Update" tippt (oder die App ganz geschlossen war).
self.addEventListener('message', e => { if (e.data === 'update') self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('party-games-') && k !== V).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
// Immer zuerst aus dem Cache: kein Netz noetig, kein Warten bei Funkloechern.
self.addEventListener('fetch', e => {
  const r = e.request;
  const u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  const root = new URL('./', location).pathname;
  const key = r.mode === 'navigate' && (u.pathname === root || u.pathname === root + 'index.html') ? 'index.html' : r;
  e.respondWith(caches.open(V).then(c => c.match(key, { ignoreSearch: true })).then(hit => hit || fetch(r)));
});
