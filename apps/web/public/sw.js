/**
 * SkyMate Service Worker — offline app shell and viewed-asset cache.
 * The shell and local images are pre-cached; remote photos cache when first viewed online.
 */
const CACHE_NAME = "skymate-offline-v13";
const APP_SHELL = [
  "./",
  "./index.html",
  "./app.js",
  "./styles.css",
  "./packages/index.json",
  "./destination-catalog.json",
  "./manifest.json",
  "./favicon.png",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png",
  "./vendor/css/all.min.css",
  "./vendor/webfonts/fa-solid-900.woff2",
  "./vendor/webfonts/fa-regular-400.woff2",
  "./vendor/webfonts/fa-brands-400.woff2",
  "./vendor/webfonts/fa-v4compatibility.woff2",
  "./images/sensoji-pagoda.jpg",
  "./images/akihabara-night.jpg",
  "./images/tsukiji-market.jpg",
  "./images/tokyo-skytree.jpg",
  "./images/meiji-jingu-illustration.svg",
  "./images/shibuya-crossing-illustration.svg",
  "./images/shinjuku-hotel-illustration.svg",
  "./images/nine-hours-pod.svg",
  "./images/haneda-hotel.svg"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(APP_SHELL))
      .then(async () => {
        try {
          const indexResponse = await fetch("./packages/index.json");
          if (!indexResponse.ok) return;
          const index = await indexResponse.json();
          const assets = [...(index.files || []), ...(index.assets || [])];
          if (assets.length) await (await caches.open(CACHE_NAME)).addAll(assets);
        } catch (error) {
          // Keep app shell installable even if a destination asset is unavailable.
        }
      })
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);

  // Keep API requests out of Cache Storage; the client has its own local guide-search fallback.
  if (url.pathname.startsWith("/api/")) {
    event.respondWith(fetch(req).catch(() => new Response(
      JSON.stringify({ offline: true, status: "client_fallback", message: "Offline guide search is available from bundled destination data." }),
      { status: 503, headers: { "Content-Type": "application/json" } }
    )));
    return;
  }

  const sameOrigin = url.origin === self.location.origin;
  const cacheable = req.method === "GET" && (sameOrigin || req.destination === "image");

  event.respondWith(
    caches.match(req).then((cached) => {
      if (cached) {
        if (cacheable) {
          event.waitUntil(fetch(req).then((response) => {
            if (response && (response.status === 200 || response.type === "opaque")) {
              return caches.open(CACHE_NAME).then((cache) => cache.put(req, response));
            }
          }).catch(() => {}));
        }
        return cached;
      }

      return fetch(req).then((response) => {
        if (!response || !cacheable || (response.status !== 200 && response.type !== "opaque")) return response;
        const copy = response.clone();
        event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.put(req, copy)).catch(() => {}));
        return response;
      }).catch(() => {
        return caches.match(req).then((cached) => {
          if (cached) return cached;
          if (req.mode === "navigate") return caches.match("./index.html");
          return Response.error();
        });
      });
    })
  );
});

