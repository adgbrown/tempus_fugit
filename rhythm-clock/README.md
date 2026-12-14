# Rhythm

An installable web clock.

## The billiard dial

Each two-colour disc combines two rhythms on a shared rectangular table.
Each rhythm interval is one wall-to-wall traversal: at a boundary, the
corresponding axis reverses rather than wrapping to the opposite side.
The paths show one traversal of the longer rhythm ahead and keep going
through each bounce. The small ring still marks the next boundary, and the
event marks still refer to the same astronomical occurrences.

The solar year (March equinox to March equinox) pairs with the seasonal
interval (between successive equinoxes and solstices), which in turn pairs
with the lunar month. The four seasonal intervals need not have equal lengths.

A teal tick on the solar-event trajectory marks the disc’s position one
full dyadic cycle ahead. The unnumbered ruler below the dial
spans a factor of 10¹⁰. Its coloured bars add the base-10 logs of adjacent
rate ratios at the same instant, with the fastest link on the left. Use
**Settings & sources** to select the chain’s endpoints.

## Publish with GitHub Pages

The app's source files are in `rhythm-clock/`. The repository workflow
`.github/workflows/pages.yml` publishes that directory as the site root, so
the deployed site root contains `index.html`. The files' relative URLs keep
the app working at a project Pages URL under the repository subpath.

Before the first deployment, open the repository's **Settings → Pages** and
set the build and deployment source to **GitHub Actions**. Push changes to
`main` to deploy automatically, or run **Deploy site to GitHub Pages** from
the Actions tab. Find the published URL in the successful deployment job's
`github-pages` environment or in **Settings → Pages**; do not assume a
username or repository URL.

## Install

- iPhone: open the site in Safari → Share → Add to Home Screen.
- Android: open the site in Chrome → menu → Install app / Add to Home screen.

The clock remains usable in a normal browser. It never forces an install
prompt. Its manifest requests standalone display and uses the included PNG
icons; the Apple touch icon is `icons/apple-touch-icon.png`.

## Offline and updates

Open the site online once so the service worker can install and cache the
app shell. It keeps cache names scoped to this app's service-worker scope.
While online, requests refresh the cache from the deployed site; when offline,
cached files are used, including the clock page for an offline reload.

Publish updates by pushing changes to `main` or running the deployment
workflow manually. Each deployment stamps the commit ID into the service
worker cache version, so an updated worker installs a fresh app shell and
removes only this app's previous cache. While online, requests also refresh
the cache from the deployed site. When an updated app is ready, an **Update
Rhythm** control appears below the clock face. The app does not cache animated
phase states.

## Location, privacy, and model status

Sydney (`-33.8688, 151.2093`) is the default. Device location is requested
only after choosing **Use my location**. A successful selection is saved
locally when browser storage is available; **Sydney** resets the selection.
Denied or unavailable location and storage leave the clock usable with the
current location. Coordinates are calculated on-device and are not sent to
an app server; hosting providers still receive ordinary website requests.

When online, the app loads Astronomy Engine 2.1.19 from jsDelivr (pinned with
integrity verification) for solar events, lunar phases, and equinoxes. If the
library cannot load or the app is offline, it falls back to its built-in
solar calculation (including approximate equinoxes and solstices) and a
mean lunar recurrence model.
Astronomy Engine runs locally in the browser; coordinates are not sent to
the CDN or an app server. The CDN receives an ordinary request for the
library file. Sunrise and sunset use the library's standard refraction and
apparent-Sun convention, not local weather or terrain. Breath and heartbeat
remain simulated.

## Local preview

From this folder:

    python3 -m http.server 8000 --bind 127.0.0.1

Then open http://localhost:8000/.

## Motto library

The clock selects one of the 50 entries in `mottos.json` at page load and
avoids the previous selection when browser storage is available. The original
text, English rendering, source, approval status, and any available reading,
attribution, or caveat are kept in the data; known attributions appear as a
small byline, and full source details for the selected motto appear under
**Settings & sources**. English-language originals display once rather than
repeating the English rendering. All 50 mottos are marked approved. These
English renderings are working translations and may vary.

Before public release, verify the Persian wording/source identification for
entry 16 against the chosen Hafez edition. Entry 18's “African proverb”
attribution is not tied to an identified language or community. Entry 20's
Greek is an excerpt and its English wording is a conventional rendering, not
a literal standalone sentence. Retain the uncertain-attribution caveats for
traditional mottos 4, 7, 11, and 29; FitzGerald's adaptation note for 13;
the ambiguity of *aiōn* in 15; translation caveats for 24, 27, 31, 33, 39,
45, 46, 47, and 49; the wording variation for 39; and the editorial spelling
note for 48. Entry 44's *technē* has a broader sense than modern “art.”

Validate the library with:

    python3 validate-mottos.py
