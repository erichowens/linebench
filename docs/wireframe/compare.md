# Compare View (Side-by-side) – ASCII wireframe

Purpose
- Visually compare two (or more) models on the same image with synchronized zoom/pan and optional diff mode.

Layout
```
+--------------------------------------------------------------------------------+
| ← Back |  Image: [ name.jpg ]  |  Sync: [x] zoom  [x] pan  |  Diff: [ ]       |
|--------------------------------------------------------------------------------|
| Left:  Model A [ LSD v ]    | Right: Model B [ SOLD2 v ]                         |
| Threshold: [===-----]       | Threshold: [=====---]                              |
| Toggles: [x] lines [ ] junc | Toggles: [x] lines [x] junc                        |
|--------------------------------------------------------------------------------|
|  [ Base + Overlay (A) ]     |  [ Base + Overlay (B) ]                            |
|  (shared viewport if Sync)  |  (shared viewport if Sync)                         |
|--------------------------------------------------------------------------------|
| Metrics (A): sAP=.. sF=.. jAP=..   |  Metrics (B): sAP=.. sF=.. jAP=..          |
+--------------------------------------------------------------------------------+
```

Interactions
- Sync toggles keep zoom/pan in lockstep; disable for independent exploration.
- Threshold sliders and layer toggles per model.
- Diff mode computes a visual difference overlay between A and B (future feature), e.g., highlight segments unique to each.
- Keyboard shortcuts: 1/2 to focus left/right, ⌘+ / ⌘- to zoom, arrow keys to pan.

Notes
- Consider a mini-map for navigation on large images.
- Later: N-way compare (A/B/C) with a horizontal scroller of panes.