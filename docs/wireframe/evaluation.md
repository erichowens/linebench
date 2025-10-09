# Single-Screen Evaluation – ASCII wireframe

Goal
- Make results legible at a glance by showing the photo/overlay, per-model scores, and VLM judgment together.

Responsive layout (desktop)
```
+----------------------------------------------------------------------------------+
| Header: LineBench  |  Image: name.jpg  |  Dataset: wireframe  |  Back           |
|----------------------------------------------------------------------------------|
| [A] Photo + Overlay (sticky)                 | [B] Scores + VLM (scrolls)         |
|----------------------------------------------+-----------------------------------|
|  [ Base image ] with overlays                | Per-model scores (sortable):       |
|  Toggles: [x] lines [x] junctions            |  +-------------------------------+ |
|  Threshold: [====----]                       |  | Model   sAP   sF   jAP   Time| |
|  Zoom: +/-  Fit  100%                        |  | LSD     .41  .57  .30   0.11s| |
|  Pan: click-drag                             |  | SOLD2   .55  .63  .44   0.48s| |
|                                              |  | HAWP    .53  .61  .42   0.36s| |
|                                              |  +-------------------------------+ |
|                                              |                                   |
|                                              | VLM judgment (collapsible):       |
|                                              |  Summary: "SOLD2 edges align best,|
|                                              |  fewer broken segments than LSD." |
|                                              |  [ Show details ]                 |
|                                              |   - Strengths per model           |
|                                              |   - Failure modes per model       |
|                                              |   - Suggested threshold tweaks    |
+----------------------------------------------------------------------------------+
```

Tablet / narrow layout (stack)
```
+----------------------------------------------------------------------------+
| Header...                                                                  |
|----------------------------------------------------------------------------|
| [A] Photo + Overlay                                                        |
|----------------------------------------------------------------------------|
| [B] Scores (table)                                                         |
|----------------------------------------------------------------------------|
| [B] VLM Judgment                                                           |
+----------------------------------------------------------------------------+
```

Interactions
- [A] remains visible while [B] scrolls on desktop (CSS: sticky container for the image pane).
- Per-model scores table: sortable by any metric; clicking a row sets the active overlay model.
- VLM block: shows a one-line summary by default; expands to detailed, bullet-pointed analysis.
- Keyboard shortcuts: 1/2/3 switch active model, +/- zoom image, arrows pan when focused.

Notes
- Keep numeric precision consistent and compact (e.g., two decimals).
- Provide explicit units for time (s/ms) and any normalized metrics.
- Make the judgment clearly labeled as AI-generated; include timestamp and model used.