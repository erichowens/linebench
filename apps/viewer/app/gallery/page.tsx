"use client";
import Link from "next/link";
import { useEffect, useState } from "react";

type Entry = {
  id: string;
  image: string;
  model: string;
  path: string; // /evaluations/<id>.json
  metrics?: { time_s?: number; lines_count?: number };
};

export default function GalleryPage() {
  const [items, setItems] = useState<Entry[]>([]);
  const [q, setQ] = useState("");
  const [sort, setSort] = useState<"time"|"lines"|"id">("time");

  useEffect(() => {
    fetch("/dataset.json").then(r=>r.json()).then(setItems).catch(()=>{});
  }, []);

const filtered = items.filter(it => {
    if (!q.trim()) return true;
    const hay = `${it.id} ${it.model} ${(it.tags||[]).join(' ')}`.toLowerCase();
    if (!q.trim()) return true;
    const hay = `${it.id} ${it.model}`.toLowerCase();
    return hay.includes(q.toLowerCase());
  }).sort((a,b)=>{
    if (sort === "time") return ((a.metrics?.time_s ?? Infinity) - (b.metrics?.time_s ?? Infinity));
    if (sort === "lines") return ((b.metrics?.lines_count ?? -1) - (a.metrics?.lines_count ?? -1));
    return a.id.localeCompare(b.id);
  });

  return (
    <div className="py-4">
      <div className="glass p-3 mb-3 flex items-center gap-3">
        <input className="glass px-3 py-2 w-full" placeholder="Search by id/model" value={q} onChange={e=>setQ(e.target.value)} />
        <select className="glass px-2 py-2" value={sort} onChange={e=>setSort(e.target.value as any)}>
          <option value="time">Fastest</option>
          <option value="lines">Most lines</option>
          <option value="id">ID</option>
        </select>
      </div>
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3">
        {filtered.map(it => (
          <Link key={it.id} href={`/evaluate/${it.id}`} className="glass overflow-hidden block">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={it.image} alt={it.id} className="w-full block" />
            <div className="p-2 text-sm opacity-90 flex items-center justify-between">
              <span>{it.model}</span>
              <span>{it.metrics?.time_s ? `${it.metrics.time_s.toFixed(3)}s` : ''}</span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}