/* LineBench Viewer Lite
   - Loads evaluation JSON via ?data=URL, file input, or drag & drop
   - Renders base image, draws overlays (lines/junctions)
   - Shows sortable per-model scores, VLM summary/details
*/

const qs = (sel) => document.querySelector(sel);
const img = qs('#imgBase');
const canvas = qs('#canvasOverlay');
const ctx = canvas.getContext('2d');
const toggleLines = qs('#toggleLines');
const toggleJunctions = qs('#toggleJunctions');
const thresholdInput = qs('#threshold');
const thresholdVal = qs('#thresholdVal');
const scoresBody = qs('#scoresTable tbody');
const vlmSummary = qs('#vlmSummary');
const vlmDetailList = qs('#vlmDetailList');
const vlmMeta = qs('#vlmMeta');

let state = {
  data: null,
  activeModelIdx: 0,
  zoom: 1,
};

function setCanvasSize() {
  if (!img.naturalWidth) return;
  canvas.width = img.naturalWidth * state.zoom;
  canvas.height = img.naturalHeight * state.zoom;
  img.style.width = `${img.naturalWidth * state.zoom}px`;
  img.style.height = `${img.naturalHeight * state.zoom}px`;
}

function drawOverlays() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const d = state.data;
  if (!d) return;
  const m = d.models[state.activeModelIdx];
  if (!m || !m.overlays) return;
  const scale = state.zoom;
  if (toggleLines.checked && Array.isArray(m.overlays.lines)) {
    ctx.strokeStyle = getComputedStyle(document.documentElement).getPropertyValue('--line').trim() || '#50b0ff';
    ctx.lineWidth = Math.max(1, 1 * scale);
    for (const ln of m.overlays.lines) {
      if (!Array.isArray(ln) || ln.length < 4) continue;
      const [x1, y1, x2, y2] = ln;
      ctx.beginPath();
      ctx.moveTo(x1 * scale, y1 * scale);
      ctx.lineTo(x2 * scale, y2 * scale);
      ctx.stroke();
    }
  }
  if (toggleJunctions.checked && Array.isArray(m.overlays.junctions)) {
    ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--junction').trim() || '#ff6b6b';
    for (const j of m.overlays.junctions) {
      if (typeof j?.x !== 'number' || typeof j?.y !== 'number') continue;
      const r = Math.max(2, 2 * scale);
      ctx.beginPath();
      ctx.arc(j.x * scale, j.y * scale, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}

function renderScores() {
  const d = state.data;
  scoresBody.innerHTML = '';
  d.models.forEach((m, i) => {
    const tr = document.createElement('tr');
    if (i === state.activeModelIdx) tr.classList.add('active');
    tr.innerHTML = `
      <td>${m.name ?? ''}</td>
      <td>${fmt(m.metrics?.sAP)}</td>
      <td>${fmt(m.metrics?.sF)}</td>
      <td>${fmt(m.metrics?.jAP)}</td>
      <td>${fmt(m.metrics?.time_s, 3)}</td>
    `;
    tr.addEventListener('click', () => {
      state.activeModelIdx = i;
      renderScores();
      drawOverlays();
    });
    scoresBody.appendChild(tr);
  });
}

function renderVLM() {
  const vlm = state.data?.vlm || {};
  vlmSummary.textContent = vlm.summary || '—';
  vlmDetailList.innerHTML = '';
  for (const line of vlm.details || []) {
    const li = document.createElement('li');
    li.textContent = line;
    vlmDetailList.appendChild(li);
  }
  if (vlm.model || vlm.timestamp) {
    vlmMeta.textContent = `${vlm.model ?? 'VLM'} • ${vlm.timestamp ?? ''}`.trim();
  } else {
    vlmMeta.textContent = '';
  }
}

function fmt(v, digits = 2) {
  return typeof v === 'number' ? v.toFixed(digits) : '—';
}

async function loadData(obj) {
  state.data = obj;
  // pick active model
  const idx = obj.models.findIndex(m => m.active);
  state.activeModelIdx = idx >= 0 ? idx : 0;
  // image
  img.onload = () => {
    state.zoom = 1;
    setCanvasSize();
    drawOverlays();
  };
  img.src = obj.image.url;
  renderScores();
  renderVLM();
}

async function loadFromUrl(url) {
  const resp = await fetch(url);
  if (!resp.ok) throw new Error(`Failed to fetch ${url}`);
  const json = await resp.json();
  await loadData(json);
}

// Sorting support
const headers = Array.from(document.querySelectorAll('#scoresTable thead th'));
let sortState = { key: 'name', dir: 1 };
headers.forEach(th => {
  th.addEventListener('click', () => {
    const key = th.dataset.key;
    if (!key) return;
    if (sortState.key === key) sortState.dir *= -1; else sortState = { key, dir: 1 };
    const d = state.data;
    d.models.sort((a,b) => {
      const va = key === 'name' ? (a.name||'') : (a.metrics?.[key] ?? -Infinity);
      const vb = key === 'name' ? (b.name||'') : (b.metrics?.[key] ?? -Infinity);
      if (va < vb) return -1 * sortState.dir;
      if (va > vb) return 1 * sortState.dir;
      return 0;
    });
    renderScores();
  });
});

// Controls
qs('#btnFit').addEventListener('click', () => { state.zoom = fitZoom(); setCanvasSize(); drawOverlays(); });
qs('#btn100').addEventListener('click', () => { state.zoom = 1; setCanvasSize(); drawOverlays(); });
qs('#btnPlus').addEventListener('click', () => { state.zoom = Math.min(8, state.zoom * 1.2); setCanvasSize(); drawOverlays(); });
qs('#btnMinus').addEventListener('click', () => { state.zoom = Math.max(0.125, state.zoom / 1.2); setCanvasSize(); drawOverlays(); });

[toggleLines, toggleJunctions].forEach(el => el.addEventListener('change', drawOverlays));
thresholdInput.addEventListener('input', (e) => { thresholdVal.textContent = Number(e.target.value).toFixed(2); /* reserved */ });

function fitZoom() {
  const wrap = document.querySelector('.canvas-wrap');
  const iw = img.naturalWidth || 1, ih = img.naturalHeight || 1;
  const zx = wrap.clientWidth / iw;
  const zy = (wrap.clientHeight) / ih;
  return Math.max(0.1, Math.min(zx, zy));
}

// File input and DnD
qs('#fileInput').addEventListener('change', async (e) => {
  const f = e.target.files?.[0];
  if (!f) return;
  const text = await f.text();
  const json = JSON.parse(text);
  await loadData(json);
});

document.addEventListener('dragover', (e) => { e.preventDefault(); });
document.addEventListener('drop', async (e) => {
  e.preventDefault();
  const f = e.dataTransfer?.files?.[0];
  if (!f) return;
  const text = await f.text();
  const json = JSON.parse(text);
  await loadData(json);
});

// URL loading
qs('#btnLoadUrl').addEventListener('click', () => {
  const urlIn = qs('#dataUrl').value.trim();
  const url = urlIn || new URLSearchParams(location.search).get('data');
  if (url) loadFromUrl(url).catch(err => alert(err.message));
});

// Auto-load if query param present
(function init() {
  const url = new URLSearchParams(location.search).get('data');
  if (url) loadFromUrl(url).catch(err => console.error(err));
})();