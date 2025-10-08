# Gallery (Grid) View – ASCII wireframe

Purpose
- Browse outputs by dataset/run, quickly spot regressions, and navigate to detail view.

Layout
```
+--------------------------------------------------------------------------------+
| Header: LineBench                         Dataset: [wireframe v]  [ Filters ] |
|--------------------------------------------------------------------------------|
| [ Run: run_smoke ]  [ Model: LSD v ]  [ Sort: name/date/metric v ]  [ Search ] |
|--------------------------------------------------------------------------------|
| [thumb]  [thumb]  [thumb]  [thumb]  [thumb]                                    |
| [thumb]  [thumb]  [thumb]  [thumb]  [thumb]                                    |
| [thumb]  [thumb]  [thumb]  [thumb]  [thumb]                                    |
|                                                                                |
| Pagination: < 1 2 3 ... >                                                      |
+--------------------------------------------------------------------------------+
```

Interactions
- Dataset selector switches root source; Run selector changes result set.
- Filters open a panel (modal or side sheet) with tag, date range, and metric thresholds.
- Clicking a thumbnail opens image_detail.md view with selected model/params.

Notes
- Thumbnails should indicate whether overlays exist (e.g., a small badge for lines/junctions).
- Future: multi-select for side-by-side compare in a compare view.