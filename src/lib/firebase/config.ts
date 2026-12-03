/**
 * The lap-time server: a Firebase project (Firestore + anonymous sign-in), set up in docs/FIREBASE.md. The web config is
 * not a secret (the rules in firestore.rules are what protect the data), but it is the owner's, so it comes from the
 * environment at build time. Without it the feature is off and laps stay in this browser, as before.
 */
export interface FirebaseWebConfig {
  apiKey: string;
  authDomain: string;
  projectId: string;
  appId: string;
}

export function firebaseConfig(): FirebaseWebConfig | null {
  const apiKey = process.env.NEXT_PUBLIC_FIREBASE_API_KEY;
  const projectId = process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID;
  const appId = process.env.NEXT_PUBLIC_FIREBASE_APP_ID;
  if (!apiKey || !projectId || !appId) return null;
  return { apiKey, projectId, appId, authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN || `${projectId}.firebaseapp.com` };
}

export const firebaseEnabled = (): boolean => firebaseConfig() !== null;
