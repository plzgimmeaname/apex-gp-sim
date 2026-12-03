"use client";

import React, { useEffect, useMemo, useState } from "react";
import trackIndex from "../../../public/tracks/index.json";
import { CARS } from "@/lib/cars/car-registry";
import { trackListed } from "@/lib/hosted-content";
import { firebaseEnabled } from "@/lib/firebase/config";
import { fetchFirebaseBoard, type FirebaseLap } from "@/lib/firebase/laps";

const fmt = (ms: number) => {
  const m = Math.floor(ms / 60000), s = (ms % 60000) / 1000;
  return `${m}:${s.toFixed(3).padStart(6, "0")}`;
};
const SEL = "rounded border border-lc-line bg-black/40 px-3 py-2 text-[15px] text-lc-chalk";

export function LeaderboardClient() {
  const tracks = useMemo(() => (trackIndex as { id: string; name: string; layout?: string }[]).filter((t) => trackListed(t.id)), []);
  const vehicles = useMemo(() => {
    const seen = new Map<string, string>();
    for (const c of CARS) if (!seen.has(c.physics)) seen.set(c.physics, c.title);
    return [...seen];
  }, []);
  const [track, setTrack] = useState(tracks[0]?.id ?? "");
  const [vehicle, setVehicle] = useState("");
  const [rows, setRows] = useState<FirebaseLap[] | null | undefined>(undefined);
  const on = firebaseEnabled();

  useEffect(() => {
    if (!on || !track) return;
    let live = true;
    setRows(undefined);
    void fetchFirebaseBoard(track, vehicle || null).then((r) => live && setRows(r));
    return () => { live = false; };
  }, [on, track, vehicle]);

  if (!on) {
    return (
      <p className="lc-body m-0 max-w-[68ch] text-[16px] leading-[1.6]">
        The lap-time server isn&apos;t switched on for this copy. Your laps are still saved in this browser. To switch it on, create a Firebase
        project and set the <code>NEXT_PUBLIC_FIREBASE_*</code> variables when building (see docs/FIREBASE.md in the repository).
      </p>
    );
  }
  const carName = (id: string) => vehicles.find(([v]) => v === id)?.[1] ?? id;
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap gap-3">
        <select className={SEL} value={track} onChange={(e) => setTrack(e.target.value)} aria-label="Circuit">
          {tracks.map((t) => <option key={t.id} value={t.id}>{t.name}{t.layout ? ` · ${t.layout}` : ""}</option>)}
        </select>
        <select className={SEL} value={vehicle} onChange={(e) => setVehicle(e.target.value)} aria-label="Car">
          <option value="">Every car</option>
          {vehicles.map(([id, title]) => <option key={id} value={id}>{title}</option>)}
        </select>
      </div>
      {rows === undefined ? <p className="lc-body m-0">Loading…</p> : rows === null ? <p className="lc-body m-0">The board could not be read right now.</p> : rows.length === 0 ? (
        <p className="lc-body m-0">No laps here yet. Be the first: drive a valid lap.</p>
      ) : (
        <table className="w-full max-w-[760px] border-collapse text-left text-[15px]">
          <thead><tr className="text-lc-slate"><th className="py-2 pr-3">#</th><th className="pr-3">Driver</th><th className="pr-3">Car</th><th className="pr-3">Time</th><th>Sectors</th></tr></thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={`${r.driver}-${r.timeMs}-${i}`} className="border-t border-lc-line">
                <td className="py-2 pr-3 tabular-nums">{i + 1}</td>
                <td className="pr-3 font-semibold">{r.driver}</td>
                <td className="pr-3">{carName(r.vehicle)}</td>
                <td className="pr-3 font-mono tabular-nums">{fmt(r.timeMs)}</td>
                <td className="font-mono text-[13px] text-lc-slate tabular-nums">{r.sectorsMs.map((s) => (s / 1000).toFixed(2)).join(" · ")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
