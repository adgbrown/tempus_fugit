#!/usr/bin/env python3
"""
Package the finished Rhythm clock for GitHub Pages.
Requires Python 3; no extra packages.

Input:  rhythm-time.html
Output: rhythm-clock/ and rhythm-clock.zip
"""

from pathlib import Path
import json
import re
import struct
import zlib
import zipfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "rhythm-time.html"
OUT = HERE / "rhythm-clock"

if not SOURCE.exists():
    raise SystemExit(
        "Save the final clock HTML as rhythm-time.html beside this script."
    )

html = SOURCE.read_text(encoding="utf-8")

if not re.search(r"</head\s*>", html, re.I):
    raise SystemExit("The input needs a complete HTML document with </head>.")

if not re.search(r"</body\s*>", html, re.I):
    raise SystemExit("The input needs a complete HTML document with </body>.")

OUT.mkdir(exist_ok=True)
(OUT / "icons").mkdir(exist_ok=True)

# Relative URLs work on GitHub Pages project sites.
head_additions = """
<!-- Home-screen app configuration -->
<meta name="theme-color" content="#344b45">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Rhythm">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="apple-touch-icon" href="./icons/apple-touch-icon.png">
<link rel="icon" type="image/png" href="./icons/icon-192.png">
"""

app_script = """
<script>
(() => {
  if (!("serviceWorker" in navigator) || !window.isSecureContext) return;

  window.addEventListener("load", async () => {
    try {
      const registration = await navigator.serviceWorker.register(
        "./sw.js", { scope: "./", updateViaCache: "none" }
      );

      let offered = false;

      function offerUpdate() {
        if (offered || !registration.waiting ||
            !navigator.serviceWorker.controller) return;

        offered = true;
        if (window.confirm("A new version of Rhythm is available. Update now?")) {
          registration.waiting.postMessage({ type: "SKIP_WAITING" });
        }
      }

      offerUpdate();

      registration.addEventListener("updatefound", () => {
        const worker = registration.installing;
        if (!worker) return;
        worker.addEventListener("statechange", () => {
          if (worker.state === "installed") offerUpdate();
        });
      });

      let reloading = false;
      navigator.serviceWorker.addEventListener("controllerchange", () => {
        if (reloading) return;
        reloading = true;
        location.reload();
      });

      // Check for a new release when returning to the app.
      document.addEventListener("visibilitychange", () => {
        if (!document.hidden) registration.update().catch(() => {});
      });
    } catch (error) {
      console.warn("Offline installation unavailable:", error);
    }
  });
})();
</script>
"""

html = re.sub(
    r"</head\s*>", lambda _: head_additions + "\n</head>",
    html, count=1, flags=re.I
)
html = re.sub(
    r"</body\s*>", lambda _: app_script + "\n</body>",
    html, count=1, flags=re.I
)

(OUT / "index.html").write_text(html, encoding="utf-8")

manifest = {
    "id": "./",
    "name": "Rhythm",
    "short_name": "Rhythm",
    "description": "Time measured in the rhythms around me.",
    "lang": "en",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "background_color": "#f0e7d4",
    "theme_color": "#344b45",
    "icons": [
        {
            "src": "./icons/icon-192.png",
            "sizes": "192x192",
            "type": "image/png",
            "purpose": "any"
        },
        {
            "src": "./icons/icon-512.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "any"
        }
    ]
}

(OUT / "manifest.webmanifest").write_text(
    json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
)

service_worker = """
// Change VERSION whenever publishing an updated release.
const VERSION = "v1";
const PREFIX = "rhythm-" + self.registration.scope + "-";
const CACHE = PREFIX + VERSION;

const FILES = [
  "./",
  "./index.html",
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

    // Versioned app shell keeps offline files consistent.
    if (request.mode === "navigate") {
      const shell = await cache.match(
        new URL("./index.html", self.registration.scope).href
      );
      return shell || fetch(request);
    }

    const cached = await cache.match(request);
    return cached || fetch(request);
  })());
});
"""

(OUT / "sw.js").write_text(service_worker.strip() + "\n", encoding="utf-8")
(OUT / ".nojekyll").write_text("", encoding="utf-8")


# Generate genuine PNG icons using only Python's standard library.
# Ivory field with a two-colour phase disc and thin centre seam.
def make_icon(size, destination):
    paper = (240, 231, 212)
    ocher = (193, 151, 50)
    indigo = (52, 95, 128)

    sample_count = 3
    radius = size * 0.285
    centre = size / 2
    seam = size * 0.009
    rows = bytearray()

    for y in range(size):
        rows.append(0)  # PNG filter: none

        for x in range(size):
            channels = [0, 0, 0]

            for sy in range(sample_count):
                for sx in range(sample_count):
                    px = x + (sx + 0.5) / sample_count
                    py = y + (sy + 0.5) / sample_count
                    dx, dy = px - centre, py - centre
                    colour = paper

                    if dx * dx + dy * dy <= radius * radius:
                        if abs(dx) > seam / 2:
                            colour = ocher if dx < 0 else indigo

                    for channel in range(3):
                        channels[channel] += colour[channel]

            divisor = sample_count * sample_count
            rows.extend(round(value / divisor) for value in channels)

    def chunk(kind, data):
        crc = zlib.crc32(kind + data) & 0xFFFFFFFF
        return (
            struct.pack(">I", len(data))
            + kind + data
            + struct.pack(">I", crc)
        )

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(
        b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    )
    png += chunk(b"IDAT", zlib.compress(bytes(rows), 9))
    png += chunk(b"IEND", b"")
    destination.write_bytes(png)


make_icon(192, OUT / "icons/icon-192.png")
make_icon(512, OUT / "icons/icon-512.png")
make_icon(180, OUT / "icons/apple-touch-icon.png")

readme = """# Rhythm

An installable web clock.

## Publish with GitHub Pages

1. Create a GitHub repository.
2. Upload the contents of this folder to its root.
3. Open Settings → Pages.
4. Select Deploy from a branch → main → / (root).
5. Open the HTTPS address shown by GitHub.

Relative paths support a project address such as:
https://USERNAME.github.io/rhythm-clock/

## Install

iPhone: open in Safari → Share → Add to Home Screen.
Android: open in Chrome → menu → Install app / Add to Home screen.

## Offline

Visit online first and allow the service worker to install.
The app should then launch offline. Verify this on your own device.

## Updates

Update the files and increment VERSION in sw.js.
Existing users will be offered an update when it is detected.

## Local preview

From this folder:

    python3 -m http.server 8000 --bind 127.0.0.1

Then open http://localhost:8000/

## Scope of this package

The supplied clock design and calculations are preserved.
This package adds icons, installation metadata, offline caching,
and a service-worker update prompt.

It does not add location persistence, modify animation scheduling,
or replace the astronomical calculations with an external library.

## Privacy

Clock calculations run on the device.
The supplied code does not send selected coordinates to an app server.
Hosting providers still receive ordinary website requests.
Do not publish private coordinates or credentials in the source.

## Model status

Sydney is the default.
Solar events are model calculations.
Lunar and annual recurrence use the supplied approximate models.
Body rhythms are simulated.
"""

(OUT / "README.md").write_text(readme, encoding="utf-8")

archive_path = HERE / "rhythm-clock.zip"
with zipfile.ZipFile(
    archive_path, "w", compression=zipfile.ZIP_DEFLATED
) as archive:
    for path in sorted(OUT.rglob("*")):
        if path.is_file():
            archive.write(path, path.relative_to(HERE))

print(f"Created folder: {OUT}")
print(f"Created ZIP:    {archive_path}")
print("Upload the folder's contents to your GitHub repository.")