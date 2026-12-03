import type { LapRecording } from "@/lib/sim/lap-types";
import { firebaseConfig } from "./config";

/**
 * Lap times on Firebase (Firestore collection `laps`, rules in firestore.rules). One document per driver, circuit and car
 * holds that driver's best time there: `<circuit>__<car>__<uid>`. The uid is an anonymous Firebase sign-in, so a browser
 * keeps its own rows without an account; the rules let a document only get faster and never be deleted.
 *
 * The SDK is loaded when first needed, so a copy without Firebase config ships none of it to the player.
 */
export interface FirebaseLap {
  driver: string;
  timeMs: number;
  sectorsMs: [number, number, number];
  trackId: string;
  vehicle: string;
  createdMs: number;
}

const MIN_LAP_MS = 15_000;
const MAX_LAP_MS = 1_800_000;
const safeId = (s: string) => s.replace(/[^a-zA-Z0-9_-]/g, "").slice(0, 64);
const cleanName = (s: string) => s.replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, 24) || "Driver";

let ready: Promise<{ db: import("firebase/firestore").Firestore; uid: string | null; fs: typeof import("firebase/firestore") } | null> | null = null;

async function client(needAuth: boolean) {
  const cfg = firebaseConfig();
  if (!cfg) return null;
  ready ??= (async () => {
    const [{ initializeApp, getApps }, authMod, fs] = await Promise.all([import("firebase/app"), import("firebase/auth"), import("firebase/firestore")]);
    const app = getApps()[0] ?? initializeApp(cfg);
    return { db: fs.getFirestore(app), uid: null as string | null, fs, authMod, app };
  })().then((c) => c as never);
  const c = (await ready) as unknown as { db: import("firebase/firestore").Firestore; fs: typeof import("firebase/firestore"); authMod: typeof import("firebase/auth"); app: import("firebase/app").FirebaseApp; uid: string | null } | null;
  if (!c) return null;
  if (needAuth && !c.uid) {
    const auth = c.authMod.getAuth(c.app);
    const cred = auth.currentUser ? { user: auth.currentUser } : await c.authMod.signInAnonymously(auth);
    c.uid = cred.user.uid;
  }
  return c;
}

export interface FirebaseSubmit { ok: boolean; improved?: boolean; error?: string }

/** Sends a finished lap: stored only when it beats this driver's best for the circuit and car */
export async function submitFirebaseLap(rec: LapRecording): Promise<FirebaseSubmit> {
  if (!firebaseConfig()) return { ok: false, error: "Firebase is not configured" };
  const t = Math.round(rec.lapTimeMs);
  if (!(t >= MIN_LAP_MS && t <= MAX_LAP_MS)) return { ok: false, error: "Lap time out of range" };
  try {
    const c = await client(true);
    if (!c || !c.uid) return { ok: false, error: "Could not sign in" };
    const { doc, getDoc, setDoc, serverTimestamp } = c.fs;
    const trackId = safeId(rec.trackId), vehicle = safeId(String(rec.vehicle));
    const ref = doc(c.db, "laps", `${trackId}__${vehicle}__${c.uid}`);
    const prev = await getDoc(ref);
    if (prev.exists() && (prev.data().timeMs as number) <= t) return { ok: true, improved: false };
    const s = rec.sectorTimesMs.map((v) => Math.max(0, Math.round(v)));
    await setDoc(ref, {
      trackId, vehicle, uid: c.uid, driver: cleanName(rec.driverName), timeMs: t, s1: s[0], s2: s[1], s3: s[2], createdAt: serverTimestamp(),
    });
    return { ok: true, improved: true };
  } catch (e) {
    return { ok: false, error: e instanceof Error ? e.message : "Upload failed" };
  }
}

/** The fastest laps on a circuit (and one car, or every car), best first */
export async function fetchFirebaseBoard(trackId: string, vehicle: string | null, max = 50): Promise<FirebaseLap[] | null> {
  try {
    const c = await client(false);
    if (!c) return null;
    const { collection, query, where, orderBy, limit, getDocs } = c.fs;
    const clauses = [where("trackId", "==", safeId(trackId)), ...(vehicle ? [where("vehicle", "==", safeId(vehicle))] : []), orderBy("timeMs", "asc"), limit(max)];
    const snap = await getDocs(query(collection(c.db, "laps"), ...clauses));
    return snap.docs.map((d) => {
      const v = d.data();
      return {
        driver: String(v.driver ?? "Driver"), timeMs: Number(v.timeMs), sectorsMs: [Number(v.s1 ?? 0), Number(v.s2 ?? 0), Number(v.s3 ?? 0)],
        trackId: String(v.trackId), vehicle: String(v.vehicle), createdMs: v.createdAt?.toMillis?.() ?? 0,
      };
    });
  } catch {
    return null;
  }
}
