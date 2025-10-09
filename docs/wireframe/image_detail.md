# Image Detail (Overlay) – ASCII wireframe

Purpose
- Inspect a single image’s detections, adjust thresholds, and compare models.

Layout
```
+--------------------------------------------------------------------------------+
| ← Back  |  Model: [ LSD v ]  |  Threshold: [====----]  |  Dataset: wireframe  |
|--------------------------------------------------------------------------------|
|  [ Base image ]                     |  [ Overlay: lines + junctions ]          |
|                                     |  Toggles: [x] lines  [ ] junctions       |
|                                     |  Colors: [ blue ] lines  [ red ] junctions|
|--------------------------------------------------------------------------------|
|  Metrics: sAP=0.42  sF=0.57  jAP=0.31  |  Save overlay  |  Copy JSON           |
+--------------------------------------------------------------------------------+
```

Interactions
- Threshold slider updates overlays in real-time.
- Toggles enable/disable overlay layers.
- Model selector switches detector output; if needed, re-renders overlays.
- Save overlay writes PNG into results; Copy JSON puts detections on clipboard.

Notes
- Prefer the single-screen evaluation layout when space allows; otherwise fall back to stacked sections on narrow viewports.
- Consider keyboard shortcuts for toggles and switching models (e.g., 1/2/3).
- Future: side-by-side compare; diff mode.
- Consider keyboard shortcuts for toggles and switching models (e.g., 1/2/3).
- Future: side-by-side compare; diff mode.