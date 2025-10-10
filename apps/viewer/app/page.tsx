"use client";
import { useEffect, useMemo, useRef, useState } from "react";

type EvalModel = {
  name: string;
  active?: boolean;
  metrics?: { sAP?: number; sF?: number; jAP?: number; time_s?: number };
  overlays?: { lines?: number[][]; junctions?: { x: number; y: number }[] };
};

type Evaluation = {
  image: { url: string; width?: number; height?: number };
  models: EvalModel[];
  vlm?: { summary?: string; details?: string[]; timestamp?: string; model?: string };
};

export default function Page() {
  const [data, setData] = useState<Evaluation | null>(null);
  const [active, setActive] = useState(0);
  const imgRef = useRef<HTMLImageElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [zoom, setZoom] = useState(1);
  const [showLines, setShowLines] = useState(true);
  const [showJunc, setShowJunc] = useState(true);

  useEffect(() => {
    fetch("/evaluation.json").then(r => r.json()).then(setData).catch(() => {});
  }, []);

  useEffect(() => {
    const img = imgRef.current, cv = canvasRef.current; if (!img || !cv) return;
    const d = data; if (!d) return;
    const model = d.models[active]; if (!model) return;
    cv.width = (img.naturalWidth || 1) * zoom;
    cv.height = (img.naturalHeight || 1) * zoom;
    img.style.width = `${(img.naturalWidth || 1) * zoom}px`;
    img.style.height = `${(img.naturalHeight || 1) * zoom}px`;
    const ctx = cv.getContext("2d"); if (!ctx) return;
    ctx.clearRect(0,0,cv.width,cv.height);
    if (showLines && Array.isArray(model.overlays?.lines)) {
      ctx.strokeStyle = "#50b0ff"; ctx.lineWidth = Math.max(1, 1 * zoom);
      for (const ln of model.overlays!.lines!) {
        const [x1,y1,x2,y2] = ln; ctx.beginPath(); ctx.moveTo(x1*zoom,y1*zoom); ctx.lineTo(x2*zoom,y2*zoom); ctx.stroke();
      }
    }
    if (showJunc && Array.isArray(model.overlays?.junctions)) {
      ctx.fillStyle = "#ff6b6b";
      for (const j of model.overlays!.junctions!) { const r= Math.max(2, 2*zoom); ctx.beginPath(); ctx.arc(j.x*zoom, j.y*zoom, r, 0, Math.PI*2); ctx.fill(); }
    }
  }, [data, active, zoom, showLines, showJunc]);

  const modelsSorted = useMemo(() => data?.models ?? [], [data]);

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '58% 42%', gap: 10, padding: 10 }}>
      <section style={{ position: 'sticky', top: 10, alignSelf: 'start' }}>
        <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
          <label><input type="checkbox" checked={showLines} onChange={e=>setShowLines(e.target.checked)} /> Lines</label>
          <label><input type="checkbox" checked={showJunc} onChange={e=>setShowJunc(e.target.checked)} /> Junctions</label>
          <button onClick={()=>setZoom(1)}>100%</button>
          <button onClick={()=>setZoom(z=>Math.max(0.125, z/1.2))}>-</button>
          <button onClick={()=>setZoom(z=>Math.min(8, z*1.2))}>+</button>
        </div>
        <div style={{ position:'relative', overflow:'auto', border:'1px solid #333', borderRadius:8 }}>
          <img ref={imgRef} src={data?.image?.url || '/placeholder.jpg'} alt="base" />
          <canvas ref={canvasRef} style={{ position:'absolute', top:0, left:0, pointerEvents:'none' }} />
        </div>
      </section>
      <section>
        <h3>Per-model scores</h3>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead><tr><th>Model</th><th>sAP</th><th>sF</th><th>jAP</th><th>Time (s)</th></tr></thead>
          <tbody>
            {modelsSorted.map((m, i)=> (
              <tr key={m.name||i} style={{ background: i===active? 'rgba(124,209,255,0.12)':'' }} onClick={()=>setActive(i)}>
                <td>{m.name}</td>
                <td>{fmt(m.metrics?.sAP)}</td>
                <td>{fmt(m.metrics?.sF)}</td>
                <td>{fmt(m.metrics?.jAP)}</td>
                <td>{fmt(m.metrics?.time_s,3)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div style={{ marginTop: 16 }}>
          <h3>VLM judgment</h3>
          <p>{data?.vlm?.summary || '—'}</p>
          <ul>
            {(data?.vlm?.details||[]).map((t,i)=>(<li key={i}>{t}</li>))}
          </ul>
          <small>{[data?.vlm?.model, data?.vlm?.timestamp].filter(Boolean).join(' • ')}</small>
        </div>
      </section>
    </div>
  );
}

function fmt(v?: number, d=2) { return typeof v==='number'? v.toFixed(d): '—'; }