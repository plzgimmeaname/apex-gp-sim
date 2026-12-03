import type { CarTelemetry } from "@/types/f1";

/**
 * The live tutorial's lessons (LiveTutorial.tsx). Each watches the player's real telemetry and moves on by itself when
 * the thing it teaches has been done; a lesson with no `done` is a read-and-continue one. Written for a first-time driver
 * who wants to end up racing well: control, the line, braking, corners, grip, limits, then a clean lap.
 */
export interface TutorialMemory {
  /** Scratch space a lesson keeps between frames; reset when the lesson starts */
  [k: string]: number | boolean | undefined;
}

export interface TutorialStep {
  id: string;
  title: string;
  /** What to do, and why it matters, in plain words */
  body: string;
  /** The keys it needs, shown as chips */
  keys?: string[];
  /** Controller / touch equivalent, one short line */
  pad?: string;
  /** How far the lesson is, 0..1, for its progress bar (absent: none) */
  progress?: (m: TutorialMemory) => number;
  /** Called every telemetry frame; true when the lesson is done. Absent: the player presses Next */
  done?: (t: CarTelemetry, m: TutorialMemory, ev: { keys: ReadonlySet<string> }) => boolean;
  /** Why the lesson is not moving, said when something is wrong right now */
  coach?: (t: CarTelemetry) => string | null;
}

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const maxSlip = (t: CarTelemetry) => Math.max(...t.tireSlipRatio.map((v) => Math.abs(v)));

export const TUTORIAL_STEPS: TutorialStep[] = [
  {
    id: "throttle",
    title: "1 · Throttle",
    body: "Hold the throttle and get the car up to 60 km/h. On a keyboard it ramps in like a pedal, so hold it down rather than tapping.",
    keys: ["W", "↑"],
    pad: "Controller: right trigger",
    progress: (m) => clamp01(((m.peak as number) || 0) / 60),
    done: (t, m) => {
      m.peak = Math.max((m.peak as number) || 0, t.speedKmh);
      return t.speedKmh >= 60 && t.throttle > 0.3;
    },
    coach: (t) => (t.speedKmh < 5 && t.throttle < 0.05 ? "Hold W or ↑ to pull away." : null),
  },
  {
    id: "steer",
    title: "2 · Steering",
    body: "Steer gently to the left, then to the right. Small inputs are faster than big ones: the tyres only grip up to a point, and sawing at the wheel scrubs speed.",
    keys: ["A", "D", "←", "→"],
    pad: "Controller: left stick",
    progress: (m) => ((m.left ? 0.5 : 0) + (m.right ? 0.5 : 0)),
    done: (t, m) => {
      const s = t.steerInput ?? t.steering;
      if (t.speedKmh > 15 && s < -0.2) m.left = true;
      if (t.speedKmh > 15 && s > 0.2) m.right = true;
      return !!(m.left && m.right);
    },
    coach: (t) => (t.speedKmh < 15 ? "Keep the throttle on: steering needs some speed." : null),
  },
  {
    id: "brake",
    title: "3 · Braking",
    body: "Get above 80 km/h, then brake firmly in a straight line down to under 40. Braking in a straight line gives the tyres all their grip for slowing down. Brake before the corner, not in it.",
    keys: ["S", "↓"],
    pad: "Controller: left trigger",
    progress: (m) => (m.fast ? 0.5 : clamp01(((m.peak as number) || 0) / 160)) + (m.braked ? 0.5 : 0),
    done: (t, m) => {
      m.peak = Math.max((m.peak as number) || 0, t.speedKmh);
      if (t.speedKmh > 80) m.fast = true;
      if (m.fast && t.brake > 0.3 && t.speedKmh < 40) m.braked = true;
      return !!m.braked;
    },
    coach: (t) => (t.wheelSlipRatios.some((v) => v < -0.35) ? "A wheel is locking up. Squeeze the brake rather than stamping on it." : null),
  },
  {
    id: "line",
    title: "4 · The racing line",
    body: "Press R to draw the racing line on the road. Its colour shows the speed it wants: slower where it asks you to brake, faster where you can lift off the brake and accelerate. It is the quickest way to learn a circuit.",
    keys: ["R"],
    done: (_t, _m, ev) => ev.keys.has("KeyR"),
  },
  {
    id: "follow",
    title: "5 · Follow the line",
    body: "Drive about 6 seconds near the line at 60 km/h or more. It is smooth and wide: it uses the whole road, kerb to kerb, so corners become gentler arcs.",
    progress: (m) => clamp01(((m.good as number) || 0) / 6),
    done: (t, m) => {
      if (t.speedKmh > 60 && Math.abs(t.gapToRacingLineM) < 3 && !t.offTrack) m.good = ((m.good as number) || 0) + 1 / 20;
      else m.good = Math.max(0, ((m.good as number) || 0) - 1 / 40);
      return ((m.good as number) || 0) >= 6;
    },
    coach: (t) => (t.speedKmh > 40 && Math.abs(t.gapToRacingLineM) > 8 ? "You are well away from the line. Steer back towards it." : null),
  },
  {
    id: "brakezone",
    title: "6 · Brake before the corner",
    body: "A corner has three jobs, in order: brake in a straight line, turn in as you ease off the brake, then accelerate from the apex. Brake once for two real corners: the HUD's target speed and the line's colour tell you where.",
    progress: (m) => clamp01(((m.zones as number) || 0) / 2),
    done: (t, m) => {
      const braking = t.brake > 0.3 && t.brakingUrgency > 0.2 && t.speedKmh > 70;
      if (braking && !m.inZone) { m.zones = ((m.zones as number) || 0) + 1; m.inZone = true; }
      if (!braking && t.brake < 0.05) m.inZone = false;
      return ((m.zones as number) || 0) >= 2;
    },
    coach: (t) => (t.brakingUrgency > 0.7 && t.throttle > 0.8 && t.speedKmh > t.targetCornerSpeedKmh + 40 ? "Corner coming up fast. Brake now." : null),
  },
  {
    id: "exit",
    title: "7 · Apex and exit",
    body: "Release the brake smoothly as you turn in, aim at the inside of the corner (the apex), then squeeze the throttle and open the steering. Do a corner at 0.8 g or more and get back on the power without sliding.",
    progress: (m) => (m.cornered ? 1 : 0),
    done: (t, m) => {
      if (Math.abs(t.lateralG) > 0.8 && t.speedKmh > 50) m.cornered = true;
      return !!(m.cornered && t.throttle > 0.4 && Math.abs(t.lateralG) > 0.4 && maxSlip(t) < 1.05);
    },
    coach: (t) => (maxSlip(t) > 1.2 ? "The tyres are sliding. Ease off the throttle and unwind the steering a little." : null),
  },
  {
    id: "limits",
    title: "8 · Track limits and kerbs",
    body: "Drive 600 m with all four wheels on the track. Kerbs are fine to clip, but running wide on grass, gravel or run-off loses grip and can invalidate the lap. Walls end your lap.",
    progress: (m) => clamp01(((m.dist as number) || 0) / 600),
    done: (t, m) => {
      if (t.speedKmh < 20) return false;
      if (t.offTrack) { m.dist = 0; return false; }
      m.dist = ((m.dist as number) || 0) + t.speedMs / 20;
      return ((m.dist as number) || 0) >= 600;
    },
    coach: (t) => (t.offTrack ? "Off the track: ease back on with the wheel straight, don't snap back across." : null),
  },
  {
    id: "grip",
    title: "9 · Tyres and grip",
    body: "Tyres are everything. They need heat to grip, and lose it when worn or overheated. Look at the tyre temperatures on the HUD. Braking, accelerating and cornering all draw from the same grip, so do one at a time, and trail the brake off as you turn in. In the rain, grip falls sharply: brake earlier and use gentle inputs.",
  },
  {
    id: "gears",
    title: "10 · Gears and boost",
    body: "The gearbox is automatic by default, so you only need the throttle. For manual gears, E shifts up and Q shifts down. Hold Space or Shift for the boost (or on a 2026 car, X for active aero and Z for Overtake Mode in a race). Use it on straights, not in corners.",
    keys: ["E", "Q", "Space", "X", "Z"],
  },
  {
    id: "pits",
    title: "11 · The pits",
    body: "In the pit lane the speed is limited: use the pit limiter (\\) before the entry line. The MFD (O) lets you request a stop, choose tyres and change settings. Stops cost time, so only box when your tyres are done or the weather changes.",
    keys: ["\\", "O"],
  },
  {
    id: "lap",
    title: "12 · A clean lap",
    body: "Now put it together: drive one complete lap, following the line, braking before corners, staying on the track. A lap only counts if it is valid, so avoid the walls and track limits. Do not go for speed yet: smooth is fast.",
    progress: (m) => clamp01(((m.lap0 as number) === undefined ? 0 : 0.5) + 0),
    done: (t, m) => {
      if (m.lap0 === undefined) m.lap0 = t.lapCount;
      return t.lapCount > (m.lap0 as number) && t.lastLapValid !== false;
    },
    coach: (t) => (t.lapInvalid ? "This lap is invalid (track limits or contact). Restart it with L, or keep going to learn." : null),
  },
  {
    id: "practice",
    title: "13 · Tools for getting faster",
    body: "Backspace restarts the session and L restarts the lap, so you can repeat a corner as often as you like. T replays what just happened. Time trials give you a ghost of your best lap to chase, and the lap telemetry shows where you brake early or lift on a straight. Change the setup in the Garage once the basics feel natural.",
    keys: ["L", "T", "Backspace", "Esc"],
  },
  {
    id: "end",
    title: "You can race",
    body: "That is everything: throttle and brake smoothly, learn the line, brake in a straight line, turn in, apex, power out, stay on the track, look after the tyres. Now go and lower your lap time. You can open this tutorial again any time from the Tutorial page.",
  },
];
