// SaralSahay service worker: cache static assets + public scheme pages.
// NEVER caches /admin, POST results, or anything with a session/profile.
const CACHE = "saralsahay-v3";
const STATIC = ["/static/css/style.css", "/static/js/accessibility.js",
                "/static/js/offline.js", "/offline", "/api/schemes.json"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(STATIC)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.pathname.startsWith("/admin")) return;
  // Static assets: cache-first.
  if (url.pathname.startsWith("/static/")) {
    e.respondWith(caches.match(req).then((hit) =>
      hit || fetch(req).then((res) => {
        const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); return res;
      })));
    return;
  }
  // Public pages + JSON: network-first, fall back to cache, then offline page.
  if (url.origin === self.location.origin) {
    e.respondWith(fetch(req).then((res) => {
      if (res.ok && !url.pathname.startsWith("/profile")) {
        const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy));
      }
      return res;
    }).catch(async () => (await caches.match(req)) ||
        (req.mode === "navigate" ? caches.match("/offline") : Response.error())));
  }
});
