# Rhythm Time

**North star:**

> Time measured in the rhythms around me, at the resolution I care about.

An art project, not a scientific instrument. Build a local, present-centred, configurable clock/calendar based on rhythms around the user. Exactness is less important than psychological naturalness, transparent approximation, and a compressible model.

## Core model

- Each rhythm has a phase `φ ∈ [0, 1)` and an estimated local frequency `f` (cycles per underlying physical duration).
- A local prediction is a tangent approximation:

  ```text
  φ(t + Δ) ≈ φ(t) + f(t) Δ  (mod 1)
  ```

- Multiple rhythm phases form a point on an n-torus.
- Rather than displaying a high-dimensional torus directly, overlay multiple **pairwise projections** on a single screen-sized flat 2-torus.
- A projection point for rhythms `i, j` is:

  ```text
  pᵢⱼ = (φᵢ, φⱼ)
  vᵢⱼ = (fᵢ, fⱼ)
  ```

  Point = current paired phase. Arrow/vector = local paired frequency. Future trajectory = local approximation. Opposite edges of the square wrap.

- Adjacent projection points share phase/frequency components. This makes them a linked chain/graph, not independent clocks.

## Visual design

- **One shared flat torus** (one square), not one panel per pair.
- Overlay coloured phase points, vectors, wrapped paths, and endpoint rings.
- The flat-torus axes are abstract pairwise phase axes; each coloured point is labelled with its pair. Do not imply all overlaid points share the same semantic x/y axes.
- Wrap geometry across all edges using ghost copies.
- Current point: filled/glowing dot.
- Local frequency: arrow/tangent vector.
- Past: short dim trail.
- Future: brighter wrapped path; uncertainty may later be rendered as widening tube.
- A trajectory should **not** use an arbitrary horizon slider. It ends at the next selected boundary of the first / longer rhythm.
- The path thereby shows how many shorter-cycle crossings occur before that next longer-rhythm event.

## Integer-count framing

A useful relationship is:

```text
next [long-rhythm boundary] ≈ N [short rhythm] cycles away
```

The count can be fractional. The integer portion counts completed short cycles; the fractional remainder locates the long event within the final short cycle.

Do not force fixed universal conversions or exact global consistency. These are local approximations/measurements and may change.

## Configured rhythms/events so far

Current desired graph (overlaid on one flat torus):

```text
season × moon
moon × sun
sun × horizon
sun × tide
tidal-segment × breath
breath × heart
```

### Definitions

- **season**: approximate tropical-year phase; phase zero is northward equinox.
- **moon**: approximate synodic lunar phase; phase zero is new moon.
- **sun**: local apparent solar phase; phase zero is local solar noon. Must use user GPS longitude when available.
- **horizon**: local sunrise → sunset → next sunrise rhythm:
  - sunrise = 0
  - sunset = 1/2
  - next sunrise = 1
  - daylight/night portions have unequal duration and local frequency changes at sunrise/sunset.
  - sunrise/sunset need GPS latitude + longitude and a specified atmospheric/horizon convention.
  - horizon may be unavailable during polar day/night; that is meaningful, not an error.
- **tide**: currently only an *approximate lunar tidal oscillator* / placeholder, NOT a local harbour-tide forecast. Eventually use an explicit station/model/observed tide stream.
- **tidal segment**: a dyadic refinement of tide, not an independent oscillator:

  ```text
  φ_tidalSegment = (2^n · φ_tide) mod 1
  ```

  Choose the smallest `2^n` such that average breaths per tidal segment are `< 100`. This bridges tide to breath without a giant ratio.
- **breath**: currently a human-average placeholder. Replace with detected breath events when possible.
- **heart**: currently a human-average placeholder. Replace with beat timestamps from Apple Health/Bluetooth/etc.

## Important design constraints

- Avoid visible cultural time constants and labels such as `minute`, `hour`, `12`, `60`, `24`, etc.
- Avoid adjacent cycle-frequency ratios above roughly **100**. Add an event stream or use dyadic refinement (`1/2^n` of a longer rhythm) to bridge large gaps.
- Don’t pretend a refinement is a newly discovered natural oscillator: label dyadic refinements as a subdivision/segment of the parent rhythm.
- All event streams are optional. Observed, predicted, estimated, and unavailable should be distinct visual states.
- Do not overpromise precision. Future predictions are uncertain for both astronomical and biological processes.
- “Now” is the natural display reference, but persistent event records may retain an underlying timestamp/model/location so they can be revisited.
- Sunrise/sunset should be included as a true `sun × horizon` pair, not merely decorative markers.

## Current prototype status

An HTML/Canvas prototype was drafted in chat. It currently includes approximate season/moon/local-sun/horizon/tide and average breath/heart phases, overlaid on one canvas. It needs cleanup and likely a rewrite, because earlier versions accumulated changes and some visible text/code used conventional time wording.

### Required default location behavior

Default to **Sydney** when GPS is unavailable; then replace with live GPS when access succeeds:

```js
const state = {
  latitude: -33.8688,
  longitude: 151.2093,
  hasLocation: true,
  locationSource: "Sydney default",
  solarDepths: [0, 3, 6, 8],
  solarDepthIndex: 1
};
```

On successful geolocation:

```js
state.latitude = position.coords.latitude;
state.longitude = position.coords.longitude;
state.hasLocation = true;
state.locationSource = "live GPS";
```

On geolocation failure, preserve Sydney and say e.g. `GPS unavailable — using Sydney default`.

## Recommended implementation tasks for OpenCode

1. **Create a clean single-file HTML prototype** (`rhythm-time.html`) rather than continuing to patch old drafts.
2. Use Canvas 2D first; support responsive phone + desktop square display.
3. Implement a robust flat-torus draw helper for wrapped dots, lines, paths, arrows, and endpoint rings.
4. Implement the rhythm-state object:

   ```ts
   type RhythmState = {
     phase: Record<string, number>;
     frequency: Record<string, number>; // internal physical units only
     availability: Record<string, "observed" | "predicted" | "estimated" | "unavailable">;
   }
   ```

5. Implement the pairwise links dynamically from a graph configuration, rather than hard-coding each drawing behavior.
6. For every link `(long, short)`, calculate the time to the next selected boundary of `long`, render a wrapped local trajectory to that endpoint, and display the short-cycle count.
7. Implement Sydney fallback and live browser geolocation. Test from localhost/HTTPS (geolocation usually fails under `file://`).
8. Keep the approximate astronomical implementation clearly labelled. For serious solar/lunar calculations later, use an ephemeris library; don’t claim accuracy from lightweight formulas.
9. Implement sunrise/sunset using location/date and ensure the horizon stream functions from the Sydney fallback.
10. Implement tidal dyadic bridge selection based on `MAX_RATIO = 100`.
11. Make average breath/heart visibly provisional and easy to replace with observed event timestamps.
12. Remove all user-facing “minutes/hours” language. Use named cycles, fractions of cycles, event counts, and dyadic subdivisions.

## Future directions

- Add actual tide station selection/data.
- Integrate Apple Health / HealthKit, Bluetooth heart-rate, or imported event timestamps.
- Add breath detection/manual breath marker.
- Add uncertainty tubes around projected trajectories.
- Add interaction: selecting a target/event highlights its projections and generates a shortest acceptable rhythm-count description.
- Add event journal: saved meaningful events with location/model/data provenance.
- Explore graph layout / pair selection so many projection points remain legible.
- Add linked pairwise projections beyond a strict chain: e.g. `sun × horizon` and `sun × tide` both attach to sun as hub.

## Conceptual references

- Conventional clocks use circles for phases. This project uses pairwise flat tori for relationships between phases.
- The future path is the local tangent through phase space, not a promise of a fixed schedule.
- Integer counts are counts of event/cycle crossings along that path.
- The project is about the shortest understandable description at the error/resolution that matters, not a single absolute universal timestamp.
