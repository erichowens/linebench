#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path("results/run_smoke")

entries = []
for sub in ["wedding", "pexels_architecture"]:
    d = ROOT / sub
    if not d.exists():
        continue
    for p in d.glob("*_overlay.png"):
        entries.append({
            "category": sub,
            "overlay": str(p.relative_to(ROOT)),
        })

ROOT.mkdir(parents=True, exist_ok=True)
(ROOT / "manifest.json").write_text(json.dumps(entries, indent=2))

html = """
<!doctype html>
<html>
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>LineBench Smoke Gallery</title>
  <style>
    body { font-family: ui-sans-serif, system-ui; background: #0b0f14; color: #e6f0ff; margin: 0; }
    header { position: sticky; top: 0; backdrop-filter: blur(12px); background: rgba(20, 28, 38, 0.6); padding: 12px 16px; border-bottom: 1px solid rgba(255,255,255,0.08); }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; padding: 16px; }
    .card { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.25); }
    .card img { width: 100%; display: block; }
    .meta { padding: 8px 12px; font-size: 12px; opacity: 0.85; }
    .badge { display: inline-block; padding: 2px 8px; background: rgba(0,255,128,0.2); border: 1px solid rgba(0,255,128,0.4); border-radius: 999px; margin-right: 8px; }
  </style>
</head>
<body>
  <header>
    <h2 style=\"margin: 0;\">LineBench Smoke Gallery (LSD baseline overlays)</h2>
  </header>
  <div class=\"grid\" id=\"grid\"></div>
  <script>
    fetch('manifest.json').then(r => r.json()).then(items => {
      const grid = document.getElementById('grid');
      items.forEach(it => {
        const card = document.createElement('div');
        card.className = 'card';
        const img = document.createElement('img');
        img.src = it.overlay;
        const meta = document.createElement('div');
        meta.className = 'meta';
        meta.innerHTML = '<span class="badge">' + it.category + '</span> ' + it.overlay;
        card.appendChild(img);
        card.appendChild(meta);
        grid.appendChild(card);
      });
    });
  </script>
</body>
</html>
"""

(ROOT / "index.html").write_text(html)
print(f"Wrote manifest.json and index.html under {ROOT}")
