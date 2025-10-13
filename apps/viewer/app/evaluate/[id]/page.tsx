"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { useParams } from "next/navigation";

function fmt(v?: number, d=2) { return typeof v==='number'? v.toFixed(d): '—'; }

type EvalModel = {
  name: string;
  active?: boolean;
  metrics?: { sAP?: number; sF?: number; jAP?: number; time_s?: number; lines_count?: number; avg_line_length?: number };
  overlays?: { lines?: number[][]; junctions?: { x: number; y: number }[] };
};

type Evaluation = {
  image: { url: string; width?: number; height?: number };
  models: EvalModel[];
  vlm?: { summary?: string; details?: string[]; timestamp?: string; model?: string };
};

export default function EvaluatePage() {
  const params = useParams<{ id: string }>();
  const id = params?.id;
  const [data, setData] = useState<Evaluation | null>(null);
  const [active, setActive] = useState(0);
  const imgRef = useRef<HTMLImageElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [zoom, setZoom] = useState(1);
  const [showLines, setShowLines] = useState(true);
  const [showJunc, setShowJunc] = useState(true);
  const [threshold, setThreshold] = useState(0.5);
  const [sortKey, setSortKey] = useState<keyof NonNullable<EvalModel["metrics"]> | "name">("time_s");
  const [sortDir, setSortDir] = useState<1|-1>(1);
  const [filterQ, setFilterQ] = useState("");

  useEffect(() => {
    if (!id) return;
    fetch(`/evaluations/${id}.json`).then(r => r.json()).then(setData).catch(()=>{});
  }, [id]);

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

  const modelsSorted = useMemo(() => {
    const arr = (data?.models ?? []).filter(m => {
      if (!filterQ.trim()) return true;
      const hay = `${m.name} ${Object.values(m.metrics||{}).join(' ')}`.toLowerCase();
      return hay.includes(filterQ.toLowerCase());
    });
    return arr.sort((a,b)=>{
      if (sortKey === 'name') return sortDir * (a.name.localeCompare(b.name));
      const va = a.metrics?.[sortKey] ?? -Infinity;
      const vb = b.metrics?.[sortKey] ?? -Infinity;
      return sortDir * ((va as number) - (vb as number));
    });
  }, [data, sortKey, sortDir, filterQ]);

  return (
    <div className="grid md:grid-cols-[58%_42%] grid-cols-1 gap-3 py-3">
      <section className="md:sticky md:top-3 md:self-start glass p-2">
        <div className="flex flex-wrap items-center gap-3 mb-2">
          <label className="flex items-center gap-2"><input type="checkbox" checked={showLines} onChange={e=>setShowLines(e.target.checked)} /> Lines</label>
          <label className="flex items-center gap-2"><input type="checkbox" checked={showJunc} onChange={e=>setShowJunc(e.target.checked)} /> Junctions</label>
          <label className="flex items-center gap-2">Th <input type="range" min={0} max={1} step={0.01} value={threshold} onChange={e=>setThreshold(parseFloat(e.target.value))} /></label>
          <div className="ml-auto flex gap-2">
            <button className="glass px-2 py-1" onClick={()=>setZoom(1)}>100%</button>
            <button className="glass px-2 py-1" onClick={()=>setZoom(z=>Math.max(0.125, z/1.2))}>-</button>
            <button className="glass px-2 py-1" onClick={()=>setZoom(z=>Math.min(8, z*1.2))}>+</button>
          </div>
        </div>
        <div className="relative overflow-auto rounded-lg border border-white/10">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img ref={imgRef} src={data?.image?.url || '/placeholder.jpg'} alt="base" />
          <canvas ref={canvasRef} className="absolute inset-0 pointer-events-none" />
        </div>
      </section>
      <section className="glass p-3">
        <h3 className="text-lg font-semibold mb-2">Per-model scores</h3>
        <div className="flex items-center gap-2 mb-2">
          <input className="glass px-2 py-1 w-full" placeholder="Filter models/metrics" value={filterQ} onChange={e=>setFilterQ(e.target.value)} />
          <select className="glass px-2 py-1" value={sortKey as any} onChange={e=>setSortKey(e.target.value as any)}>
            <option value="time_s">Time</option>
            <option value="lines_count">Lines</option>
            <option value="avg_line_length">Avg len</option>
            <option value="name">Name</option>
          </select>
          <button className="glass px-2 py-1" onClick={()=>setSortDir(d=>d*-1)}>{sortDir===1? 'Asc' : 'Desc'}</button>
        </div>
        <div className="overflow-auto">
          <table className="w-full text-sm">
            <thead className="text-muted">
              <tr>
                <th className="text-left py-1 pr-2">Model</th>
                <th className="text-left py-1 pr-2">Time (s)</th>
                <th className="text-left py-1 pr-2">Lines</th>
                <th className="text-left py-1 pr-2">Avg len</th>
              </tr>
            </thead>
            <tbody>
              {modelsSorted.map((m, i)=> (
                <tr key={m.name||i} className={i===active? 'bg-white/10' : ''} onClick={()=>setActive(i)}>
                  <td className="py-1 pr-2">{m.name}</td>
                  <td className="py-1 pr-2">{fmt(m.metrics?.time_s,3)}</td>
                  <td className="py-1 pr-2">{m.metrics?.lines_count ?? '—'}</td>
                  <td className="py-1 pr-2">{fmt(m.metrics?.avg_line_length,2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-4">
          <h3 className="text-lg font-semibold mb-1">VLM judgment</h3>
          <p className="opacity-90">{data?.vlm?.summary || '—'}</p>
          <ul className="list-disc pl-5">
            {(data?.vlm?.details||[]).map((t,i)=>(<li key={i}>{t}</li>))}
          </ul>
          <small className="opacity-70">{[data?.vlm?.model, data?.vlm?.timestamp].filter(Boolean).join(' • ')}</small>
        </div>
      </section>
    </div>
  );
}