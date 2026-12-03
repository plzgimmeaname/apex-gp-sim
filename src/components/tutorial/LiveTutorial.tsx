"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { CarTelemetry } from "@/types/f1";
import { TUTORIAL_STEPS, type TutorialMemory } from "./tutorial-steps";

/** The slice of the drive session the tutorial needs */
export interface TutorialSession {
  getTelemetry: () => CarTelemetry;
  subscribeTelemetry: (listener: () => void) => () => void;
}

export interface LiveTutorialProps {
  session: TutorialSession | null;
  /** The game's phase: lessons run only while "driving" */
  phase: string;
  onClose: () => void;
}

const DONE_KEY = "apexgp.tutorial.done";

/**
 * The in-game live tutorial: a panel over the drive that gives one lesson at a time, watches the player's real
 * telemetry, says what is going wrong as it happens, and moves on when the lesson is done. Enter or the Next button skips
 * ahead, Back goes back, Esc is the game's own pause menu and is left alone.
 */
export const LiveTutorial: React.FC<LiveTutorialProps> = ({ session, phase, onClose }) => {
  const [index, setIndex] = useState(0);
  const [progress, setProgress] = useState(0);
  const [coach, setCoach] = useState<string | null>(null);
  const [flash, setFlash] = useState(false);
  const memory = useRef<TutorialMemory>({});
  const keys = useRef<Set<string>>(new Set());
  const step = TUTORIAL_STEPS[index];
  const last = index === TUTORIAL_STEPS.length - 1;
  const driving = phase === "driving";

  const go = useCallback((to: number) => {
    memory.current = {};
    keys.current = new Set();
    setProgress(0);
    setCoach(null);
    setIndex(Math.max(0, Math.min(TUTORIAL_STEPS.length - 1, to)));
  }, []);

  // keys the lessons ask for (the game itself handles them)
  useEffect(() => {
    const down = (e: KeyboardEvent) => keys.current.add(e.code);
    window.addEventListener("keydown", down);
    return () => window.removeEventListener("keydown", down);
  }, []);

  // advance by Enter on a read-and-continue lesson only: Enter also drives the menus
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!driving) return;
      if (e.code === "KeyN" && e.shiftKey) go(index + 1);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [driving, go, index]);

  useEffect(() => {
    if (!session || !driving || !step.done) return;
    const tick = () => {
      const t = session.getTelemetry();
      if (step.progress) setProgress(Math.max(0, Math.min(1, step.progress(memory.current))));
      setCoach(step.coach ? step.coach(t) : null);
      if (step.done && step.done(t, memory.current, { keys: keys.current })) {
        setFlash(true);
        window.setTimeout(() => setFlash(false), 700);
        go(index + 1);
      }
    };
    const off = session.subscribeTelemetry(tick);
    return off;
  }, [session, driving, step, index, go]);

  useEffect(() => {
    if (last) try { localStorage.setItem(DONE_KEY, "1"); } catch { /* storage can be off */ }
  }, [last]);

  // Over a menu or the setup wizard the panel would sit behind it: lessons show once the car is on the track
  if (!driving) return null;

  const readOnly = !step.done;
  const chips = useMemo(() => step.keys ?? [], [step]);

  return (
    <div
      className="pointer-events-none fixed bottom-4 left-4 z-40 max-w-[min(26rem,calc(100vw-2rem))]"
      role="region"
      aria-label="Live tutorial"
    >
      <div className={`pointer-events-auto rounded-xl border bg-black/80 p-4 text-lc-chalk shadow-2xl backdrop-blur transition-colors ${flash ? "border-lime-300" : "border-lc-line"}`}>
        <div className="mb-2 flex items-center justify-between gap-3 text-[11px] uppercase tracking-[0.14em] text-lc-slate">
          <span>Live tutorial · {index + 1}/{TUTORIAL_STEPS.length}</span>
          <button type="button" onClick={onClose} className="rounded px-1.5 py-0.5 hover:bg-white/10" aria-label="Close the tutorial">Close ✕</button>
        </div>
        <div className="mb-1 text-[17px] font-bold">{step.title}</div>
        {!driving ? (
          <p className="m-0 text-[14px] leading-snug text-lc-fog">Choose <strong>Drive</strong> to begin. The lessons start once you are on the track.</p>
        ) : (
          <>
            <p className="m-0 text-[14px] leading-snug text-lc-fog">{step.body}</p>
            {chips.length || step.pad ? (
              <div className="mt-2 flex flex-wrap items-center gap-1.5">
                {chips.map((k) => (
                  <kbd key={k} className="rounded border border-lc-keyline bg-white/10 px-1.5 py-0.5 font-mono text-[12px]">{k}</kbd>
                ))}
                {step.pad ? <span className="text-[12px] text-lc-slate">{step.pad}</span> : null}
              </div>
            ) : null}
            {step.progress ? (
              <div className="mt-3 h-1.5 overflow-hidden rounded bg-white/10" aria-hidden>
                <div className="h-full bg-lime-300 transition-[width] duration-150" style={{ width: `${Math.round(progress * 100)}%` }} />
              </div>
            ) : null}
            {coach ? <p className="m-0 mt-2 text-[13px] font-semibold text-amber-300">{coach}</p> : null}
          </>
        )}
        <div className="mt-3 flex items-center justify-between gap-2">
          <button type="button" disabled={index === 0} onClick={() => go(index - 1)} className="rounded border border-lc-line px-2.5 py-1 text-[13px] disabled:opacity-30 hover:bg-white/10">Back</button>
          {last ? (
            <button type="button" onClick={onClose} className="rounded bg-lime-300 px-3 py-1 text-[13px] font-bold text-black">Finish</button>
          ) : (
            <button type="button" onClick={() => go(index + 1)} className={`rounded px-3 py-1 text-[13px] font-semibold ${readOnly ? "bg-lime-300 text-black" : "border border-lc-line hover:bg-white/10"}`}>
              {readOnly ? "Next" : "Skip"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
