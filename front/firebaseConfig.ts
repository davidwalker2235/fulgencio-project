import { getApps, initializeApp } from "firebase/app";
import { getDatabase } from "firebase/database";
import { getRuntimeConfig } from "./app/runtimeConfig";

/** Initialize in browser effects/handlers, so server rendering needs no connection. */
export function getFirebaseDatabase() {
  const firebase = getRuntimeConfig()?.firebase;
  if (!firebase?.databaseURL) throw new Error("Firebase database URL is not configured.");
  const app = getApps()[0] || initializeApp(firebase);
  return getDatabase(app);
}
