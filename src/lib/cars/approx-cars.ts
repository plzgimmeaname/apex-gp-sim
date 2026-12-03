import { F1_2026_SOUND } from "@/lib/sim/CarAudio";
import type { CarDefinition, CarSkin } from "./car-registry";
import { APPROX_SKINS } from "./approx-skins";

/**
 * The cars librecorsa.org hosts besides the two prototypes, as this port has them: the same physics, with a low-poly
 * stand-in body of our own (scripts/cars/approx, from each car's wheelbase, track and tyre sizes) in place of the modders'
 * models, which aren't in the repository. So each is credited to this project as an approximation, not to the real
 * model's author, who stays credited on librecorsa.org. Their recorded engine banks are hosted-only too: they play the
 * project's own 2026 bank, its rpm scaled to the car's own limiter. Hosted liveries are textures, so each car instead gets
 * colour-and-shape liveries of our own (approx-skins.ts, built by scripts/cars/approx/build_liveries.py): a body per livery,
 * with no logos or sponsors. F1 2007 keeps its drivers, each on their team's coloured body.
 */
const REPO = "https://github.com/plzgimmeaname/apex-gp-sim";
const KEEP = new Set(["lc26", "lc25"]);

export const APPROX_CAR_IDS: readonly string[] = [
  "f1-2007", "amg-gt3", "bmw-m4-gt3", "mtr-496r", "lc-lmdh", "liana", "nissan-r33-jgtc", "nissan-r32-jtcc",
  "bmw-m1-procar", "vw-scirocco-gtx", "chaparral-2d", "chaparral-2d-67", "porsche-934-rsr",
];

const plainSkin = (s: CarSkin): CarSkin => ({
  id: s.id,
  name: s.name,
  swatch: s.swatch,
  ...(s.modelUrl ? { modelUrl: s.modelUrl } : {}),
  useModelPaint: true,
});

export function approxCar(c: CarDefinition): CarDefinition {
  if (KEEP.has(c.id)) return c;
  const { tyreCredit: _t, soundCredit: _s, modelSource: _m, ...rest } = c;
  return {
    ...rest,
    credit: {
      title: `${c.title} (approximate model)`,
      author: "Apex GP Sim",
      url: REPO,
      license: "AGPL-3.0-or-later",
      licenseUrl: `${REPO}/blob/main/LICENSE`,
      note: "A low-poly stand-in on the real car's physics. The accurate model on librecorsa.org is its modder's work.",
    },
    skins: c.id === "f1-2007" ? c.skins?.map(plainSkin) : APPROX_SKINS[c.id],
    sound: { ...F1_2026_SOUND, physicsLimiterRpm: c.sound.limiterRpm },
  };
}
