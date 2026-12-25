// Offline cache. The app shell refreshes with every update; the 11 MB reader is cached separately
// and only downloaded again when it changes. prices.json is always fetched fresh when online.
const SHELL = "fuel-shell-ed455da6", LIBS = "fuel-libs-7ef42071";
const SHELL_FILES = ["./", "index.html", "cars.js", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png"], LIB_FILES = ["lang/eng-traineddata-gz.wasm", "lib/core/tesseract-core-lstm.wasm.js", "lib/core/tesseract-core-simd-lstm.wasm.js", "lib/ocr-worker.js", "lib/tesseract.min.js", "lib/worker.min.js"];
self.addEventListener("install", e => e.waitUntil((async () => {
  await (await caches.open(SHELL)).addAll(SHELL_FILES.map(u => new Request(u, { cache: "reload" })));
  const lc = await caches.open(LIBS);
  for (const u of LIB_FILES) if (!(await lc.match(u))) await lc.add(new Request(u, { cache: "reload" }));
  await self.skipWaiting();
})()));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== SHELL && k !== LIBS).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const u = new URL(e.request.url);
  if (u.pathname.endsWith("/prices.json")) { e.respondWith(fetch(e.request).catch(() => caches.match("prices.json", { ignoreSearch: true }))); return; }
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request)));
});
