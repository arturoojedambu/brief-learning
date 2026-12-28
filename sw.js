// Guarda la app y la última edición para leerlas sin conexión. Con red, siempre gana lo más nuevo.
const P = 'brief-', C = P + 'v1'; // prefijo propio: otras apps comparten el mismo dominio
const BASE = ['./', 'index.html', 'edition.json', 'manifest.webmanifest', 'icono-192.png', 'icono-512.png'];
// Las letras se guardan desde la primera visita. Si alguna falla, la app se instala igual y se guarda al usarla.
const LETRAS = ['ibm-plex-sans-latin-400-normal', 'ibm-plex-sans-latin-500-normal', 'ibm-plex-sans-latin-600-normal', 'newsreader-latin-400-italic', 'newsreader-latin-400-normal', 'newsreader-latin-500-italic', 'newsreader-latin-500-normal', 'newsreader-latin-600-normal'].map((n) => `fonts/${n}.woff2`);
self.addEventListener('install', (e) => e.waitUntil(caches.open(C).then((c) => c.addAll(BASE).then(() => Promise.all(LETRAS.map((u) => c.add(u).catch(() => {}))))).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => x.startsWith(P) && x !== C).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const key = u.origin + u.pathname;
  const save = (r) => { if (r.ok) { const k = r.clone(); caches.open(C).then((c) => c.put(key, k)); } return r; };
  if (u.pathname.includes('/fonts/')) { e.respondWith(caches.match(key).then((h) => h || fetch(e.request).then(save))); return; }
  e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(save).catch(() => caches.match(key).then((h) => h || Response.error())));
});
