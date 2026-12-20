# `jupiter.json` Spec — Jupiter Feed

## Purpose

Values for AstroPlanner's Jupiter planner that are measured by observers rather than computed.
Today that is the Great Red Spot's position. The planner computes Jupiter's rotation (System II
central meridian) and the Galilean moons itself; the Red Spot drifts irregularly in longitude,
so its position is published here and can be updated without an app release. Published via
GitHub Pages at:

```
https://jeffrwatts.github.io/AstroPlannerData/mobile/jupiter.json
```

Hand-edited; no notebook produces it.

## Format

```json
{
  "greatRedSpot": {
    "systemIILongitudeDegrees": 91.0,
    "epoch": "2026-06-01",
    "driftDegreesPerMonth": 1.75,
    "source": "Sky & Telescope Great Red Spot transit model (JUPOS trend)"
  }
}
```

| Field | Type | Meaning |
|---|---|---|
| `greatRedSpot.systemIILongitudeDegrees` | number | The Red Spot's System II longitude, in degrees, on `epoch` |
| `greatRedSpot.epoch` | string, `YYYY-MM-DD` | The date (0h UTC) the longitude applies to |
| `greatRedSpot.driftDegreesPerMonth` | number | Change in longitude per month (365.25 / 12 days); positive = increasing longitude (the spot drifts west) |
| `greatRedSpot.source` | string | Where the values came from, for whoever updates them next |

The app's longitude on a date is
`systemIILongitudeDegrees + driftDegreesPerMonth × (days since epoch) / (365.25 / 12)`, taken modulo
360. Apps should ignore fields they don't know, so new values (other features, Saturn) can be added.

## Accuracy and updating

A 1° error moves predicted transit times by about 1⅔ minutes. The spot also oscillates about
±1° over a 90-day period, which a straight-line drift doesn't follow, so expect a few minutes of
error at best.

Update when a fresh measurement differs by more than a few degrees: set the new longitude, today's
date as `epoch`, and the current drift rate. Good sources are JUPOS (measured longitudes), the BAA
Jupiter section, and Sky & Telescope's transit-times page, which states the model it uses. The
first value (91.0° on 2026-06-01 at 1.75°/month) is Sky & Telescope's 2026 model.
