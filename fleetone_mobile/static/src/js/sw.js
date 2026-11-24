
const CACHE = "fleetone-mobile-shell-v2-inspections";
const SHELL = [
    "/fleetone/mobile/app",
    "/fleetone/mobile/manifest.webmanifest",
    "/fleetone_mobile/static/src/js/mobile_app.js",
    "/fleetone_mobile/static/src/js/inspection_app.js",
    "/fleetone_mobile/static/src/css/pwa.css",
];

self.addEventListener("install", (event) => {
    event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).catch(() => undefined));
    self.skipWaiting();
});

self.addEventListener("activate", (event) => {
    event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key)))));
    self.clients.claim();
});

self.addEventListener("fetch", (event) => {
    const request = event.request;
    if (request.method !== "GET") return;
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/fleetone/mobile/") && !url.pathname.startsWith("/fleetone_mobile/static/")) return;
    event.respondWith(fetch(request).then((response) => {
        if (response.ok && url.pathname !== "/fleetone/mobile/bootstrap" && url.pathname !== "/fleetone/mobile/inbox") {
            const copy = response.clone();
            caches.open(CACHE).then((cache) => cache.put(request, copy));
        }
        return response;
    }).catch(() => caches.match(request)));
});

