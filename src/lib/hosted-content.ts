/**
 * What a copy of the game can list. The repository carries only RISE Motordrome and the 2026 prototype car (its
 * body, liveries and sound in `public/cars/f12026/`); every other car and circuit lives on librecorsa.org
 * only, in the librecorsa-assets R2 bucket, which `cloudflare/worker.js` serves from the same paths. So a clone lists
 * just what it has, and the deploy (`.github/workflows/deploy-pages.yml`) sets `NEXT_PUBLIC_HOSTED_CONTENT=1` to list
 * everything. Set it in `.env.local` too if you have the hosted files in `public/` (they are gitignored).
 */
export const HOSTED_CONTENT = process.env.NEXT_PUBLIC_HOSTED_CONTENT === "1";

/** The cars in the repository: both F1 prototypes ship with their models and sound banks */
export const REPO_CAR_IDS: ReadonlySet<string> = new Set(["lc26", "lc25"]);

/** The circuits in the repository: RISE Motordrome, and approximate layouts of the hosted ones (scripts/tracks/approx) */
export const REPO_TRACK_IDS: ReadonlySet<string> = new Set([
  "rwanda_official_short",
  "rwanda_official",
  "chang",
  "okayama",
  "okayama_piper",
  "okayama_drift",
  "spielberg",
  "spielberg_south",
  "spielberg_inner",
  "monaco",
  "dunsfold",
  "istanbul_park",
  "oschersleben",
  "grobnik",
  "barbagallo",
  "vir",
  "le_mans_82",
  "sachsenring",
  "sachsenring_short",
  "norisring",
  "vir_north",
  "vir_south",
  "vir_grand_east",
  "vir_grand_west",
  "vir_patriot",
  "vir_patriot_reverse",
  "bridgehampton",
  "speedvegas",
  "riverside",
  "riverside_short",
  "riverside_nascar",
  "watkins_glen",
  "watkins_glen_short",
  "willow_springs",
  "qiddiya",
  "las_vegas",
  "jeddah",
]);

/** Whether this copy lists a car */
export const carListed = (id: string): boolean => HOSTED_CONTENT || REPO_CAR_IDS.has(id);

/** Whether this copy lists a circuit */
export const trackListed = (id: string): boolean => HOSTED_CONTENT || REPO_TRACK_IDS.has(id);
