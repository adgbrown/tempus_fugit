const VERSION = "__BUILD_VERSION__";
const PREFIX = "rhythm-" + self.registration.scope + "-";
const CACHE = PREFIX + VERSION;

const FILES = [
  "./",
  "./index.html",
  "./mottos.json",
  "./sw.js",
  "./manifest.webmanifest",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png"
];

self.addEventListener("install", event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    const requests = FILES.map(path =>
      new Request(new URL(path, self.registration.scope), {
        cache: "reload"
      })
    );
    await cache.addAll(requests);
  })());
});

self.addEventListener("message", event => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(
      names
        .filter(name => name.startsWith(PREFIX) && name !== CACHE)
        .map(name => caches.delete(name))
    );
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;

  const scope = new URL(self.registration.scope);
  const url = new URL(request.url);

  if (url.origin !== scope.origin ||
      !url.pathname.startsWith(scope.pathname)) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const response = await fetch(request);
      if (response.ok) await cache.put(request, response.clone());
      return response;
    } catch (error) {
      const cached = await cache.match(request);
      if (cached) return cached;

      if (request.mode === "navigate") {
        const shell = await cache.match(
          new URL("./index.html", self.registration.scope).href
        );
        if (shell) return shell;
      }
      throw error;
    }
  })());
});
