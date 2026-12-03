# Apex GP Sim

**A port of [LibreCorsa](https://librecorsa.org), the open-source browser racing simulator, running as a static GitHub Pages site.**

Live: https://plzgimmeaname.github.io/apex-gp-sim/

This is a fork of [librecorsa/librecorsa](https://github.com/librecorsa/librecorsa) by **Alp Yalay** and its contributors. All of the simulator, its 500 Hz physics, tyre model, AI, rules and interface, is their work. This port is not the official site: it carries its own name and logo, as LibreCorsa's [trademark policy](TRADEMARK.md) asks of forks. For the real thing, play at **[librecorsa.org](https://librecorsa.org)**.

## What is and isn't different

- **Renamed and re-logoed** (`src/lib/site.ts`, `src/components/ui/LibreCorsaLogo.tsx`, `public/branding/`). The code keeps its original structure, file names and history.
- **Built as a static site for GitHub Pages** (`.github/workflows/pages.yml`, `NEXT_PUBLIC_BASE_PATH=/apex-gp-sim`). LibreCorsa's own Cloudflare workflows are disabled.
- **Circuits:** RISE Motordrome (both layouts) is LibreCorsa's own. For every other circuit LibreCorsa hosts, this port has an **approximate layout of our own**: the real name, lap length, corner count and direction, drawn from memory as a corner sequence (`scripts/tracks/approx/layouts.py`), modelled in Blender and built with LibreCorsa's own pipeline (`scripts/tracks/approx/approx_circuit.py`). They are **not** the accurate scans and models on librecorsa.org, whose authors' work isn't in this repository, and they're credited to this project as approximations. 35 of the 37 circuits are rebuilt; the two hill climbs (Borgloh, Goodwood) aren't, because LibreCorsa's Blender builder supports closed circuits only. Racing lines are minimum-curvature lines, not the lap-time-optimised ones.
- **Cars:** only the LC26 and LC25 prototypes, which are in the repository. The other cars are hosted-only and aren't recreated.
- **No online services.** The Cloudflare Worker that runs accounts, lap boards, open races and rooms isn't deployed, so those features are off. Local lap times, ghosts, replays, AI races, career and setups work in your browser.
- The original README is kept as [README.upstream.md](README.upstream.md).

## Licences and credits

- Code: GNU AGPL-3.0-or-later (see [LICENSE](LICENSE)); this repository is the corresponding source of the site. Earlier code stays under its MIT notices (see [CREDITS.md](CREDITS.md)).
- 3D models, circuits and audio keep their own licences, several non-commercial (RISE Motordrome is CC BY-NC-SA 4.0, by Alp Yalay). See [CREDITS.md](CREDITS.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Don't use this site's assets commercially.
- "LibreCorsa" and its logos are trademarks of Alp Yalay and are not used for this site's name or logo.
- Independent fan project. Not affiliated with Formula 1, the FIA, any team or any circuit.

To report a problem with this copy, open an issue here. To ask the LibreCorsa author about the original, see [librecorsa.org](https://librecorsa.org).
