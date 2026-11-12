// Minimal service worker for offline support.
// Caches the shell + the ONNX model on first load so the app works offline.
const CACHE = "cropspot-v2";
const SHELL = [
  "./",
  "./index.html",
  "./app.js",
  "./style.css",
  "./manifest.json",
  "./prototypes.json",
  "./model/crop_disease_model.onnx",
  "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.19.2/dist/ort.min.js",
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(SHELL).catch(() => {}))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  // Cache-first for same-origin + our CDN script
  if (
    url.origin === location.origin ||
    url.href.startsWith("https://cdn.jsdelivr.net/npm/onnxruntime-web/")
  ) {
    e.respondWith(
      caches.match(e.request).then((hit) =>
        hit ||
        fetch(e.request)
          .then((res) => {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy));
            return res;
          })
          .catch(() => hit)
      )
    );
  }
});
