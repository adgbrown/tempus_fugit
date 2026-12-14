# Rhythm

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
