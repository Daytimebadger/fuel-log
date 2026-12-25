# Writes sw.js (offline cache with versioned names), manifest and icons. Run after any change: python3 build.py
import hashlib, json, os, re
from PIL import Image, ImageDraw
shell = ['./', 'index.html', 'cars.js', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png']
libs = sorted(os.path.join(r, f) for d in ['lib', 'lang'] for r, _, fs in os.walk(d) for f in fs if not f.endswith('.txt'))
h = hashlib.sha1()
for f in ['index.html', 'cars.js']: h.update(re.sub(rb"APP_VERSION='[^']*'", b'', open(f, 'rb').read()))
ver = h.hexdigest()[:8]
hl = hashlib.sha1()
for f in libs: hl.update(f.encode()); hl.update(open(f, 'rb').read())
libver = hl.hexdigest()[:8]
s = open('index.html').read()
s = re.sub(r"window\.APP_VERSION='[^']*';", '', s)
s = s.replace("<script src=\"cars.js\"></script>", "<script src=\"cars.js\"></script>\n<script>window.APP_VERSION='%s';</script>" % ver, 1) if "APP_VERSION='" not in s else re.sub(r"APP_VERSION='[^']*'", "APP_VERSION='%s'" % ver, s)
open('index.html', 'w').write(s)
open('sw.js', 'w').write('''// Offline cache. The app shell refreshes with every update; the 11 MB reader is cached separately
// and only downloaded again when it changes. prices.json is always fetched fresh when online.
const SHELL = "fuel-shell-%s", LIBS = "fuel-libs-%s";
const SHELL_FILES = %s, LIB_FILES = %s;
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
''' % (ver, libver, json.dumps(shell), json.dumps(libs)))
json.dump({"name": "Fuel Log", "short_name": "Fuel Log", "start_url": "./", "scope": "./", "display": "standalone",
  "background_color": "#e9eaec", "theme_color": "#e9eaec",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
  open('manifest.webmanifest', 'w'), indent=1)
def icon(n):
    k = n / 512; im = Image.new('RGB', (n, n), (16, 17, 19)); d = ImageDraw.Draw(im)
    d.pieslice([96*k, 120*k, 416*k, 440*k], 180, 360, fill=None, outline=(236, 238, 240), width=max(2, int(26*k)))
    d.line([256*k, 280*k, 360*k, 190*k], fill=(255, 79, 0), width=max(2, int(30*k)))
    d.ellipse([226*k, 250*k, 286*k, 310*k], fill=(255, 79, 0))
    d.rounded_rectangle([150*k, 340*k, 362*k, 372*k], radius=14*k, fill=(236, 238, 240))
    im.save('icon-%d.png' % n)
for n in (180, 192, 512): icon(n)
print('version', ver, 'libs', libver)
