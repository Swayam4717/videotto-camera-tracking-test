# Notes

## Bugs Found

### 1. Dead-zone condition incorrect
- Root cause: Movement triggered whenever face offset was non-zero instead of exceeding dead-zone bounds.
- Fix: Compared offsets against dead-zone thresholds (`dz_half_w`, `dz_half_h`).

### 2. Snap logic not applied
- Root cause: Scene cuts and speaker switches were detected but still used smoothing instead of instant snap.
- Fix: Applied immediate crop reposition and skipped smoothing on snap frames.

## Debouncer Design

Implemented speaker-ID debouncing using run-length encoding.

- Short runs (< min_hold_frames) are treated as noise
- Replaced with nearest stable speaker ID
- Prefer previous stable run, fallback to next if needed
- `None` segments are preserved

## Tests Added

- Regression tests for:
  - Dead-zone hold behavior
  - Movement when exiting dead-zone
  - Scene cut snapping
  - Speaker switch snapping

- Debouncer tests for:
  - Flicker removal
  - Edge cases (None, no stable runs, etc.)
