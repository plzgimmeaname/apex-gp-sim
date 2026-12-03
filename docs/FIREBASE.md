# Lap times on Firebase

Apex GP Sim can keep a lap-time board on Firebase instead of LibreCorsa's Cloudflare Worker, which a static GitHub Pages site can't run. It uses **Firestore** for the times and **anonymous sign-in** so each browser owns its own rows without an account. Without the settings below the feature is off and laps stay in the browser.

## What it stores

One document per driver, circuit and car, id `<circuit>__<car>__<uid>`, in the `laps` collection: `trackId`, `vehicle`, `uid`, `driver` (24 characters at most), `timeMs`, `s1`, `s2`, `s3` and `createdAt`. `firestore.rules` lets anyone read, lets a signed-in browser create its own best, lets it replace that only with a **faster** time, and never lets anything be deleted from the client.

The game uploads a lap when it is valid, not driven by the autopilot and has no mod content (`src/components/LibreCorsaSimulator.tsx`, `src/lib/firebase/laps.ts`). The board is at `/leaderboard`.

## Set it up

1. In the [Firebase console](https://console.firebase.google.com) create a project and add a **Web app**. Copy its config.
2. **Build > Authentication > Sign-in method:** turn on **Anonymous**. Under **Settings > Authorized domains** add `plzgimmeaname.github.io` (your Pages domain).
3. **Build > Firestore Database:** create a database (production mode).
4. Deploy the rules and indexes: `npx firebase-tools deploy --only firestore --project <project id>`.
5. In the GitHub repository, **Settings > Secrets and variables > Actions > Variables**, add `NEXT_PUBLIC_FIREBASE_API_KEY`, `NEXT_PUBLIC_FIREBASE_PROJECT_ID`, `NEXT_PUBLIC_FIREBASE_APP_ID` (and `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN` if it isn't `<project id>.firebaseapp.com`). They are web config, not secrets. Push, and the Pages workflow builds with them.

For local development put the same variables in `.env.local`.

## Limits

This is a basic board. The rules check the shape and range of a time (15 s to 30 min) but a determined player can still submit a made-up time, because nothing replays the lap on a server, as LibreCorsa's own board does. Use it for friendly competition. Anonymous accounts are per browser, so clearing site data starts a new driver.
