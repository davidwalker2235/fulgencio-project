/**
 * Public settings the browser needs, read from the container's environment when
 * the server renders a page (not when the image is built), so each deployment
 * can set them. The root layout publishes them as window.__FULGENCIO_CONFIG__.
 */
export type RuntimeConfig = {
  /** Base URL of the API as the browser sees it, such as "/api". Empty: deduced from the page's address. */
  apiUrl: string;
  firebase: {
    apiKey: string;
    authDomain: string;
    databaseURL: string;
    projectId: string;
    appId: string;
  };
};

declare global {
  interface Window {
    __FULGENCIO_CONFIG__?: RuntimeConfig;
  }
}

/** Server side: the settings from the environment (API_URL, FIREBASE_*). */
export function readRuntimeConfig(): RuntimeConfig {
  const env = process.env;
  return {
    apiUrl: env.API_URL ?? "",
    firebase: {
      apiKey: env.FIREBASE_API_KEY ?? "",
      authDomain: env.FIREBASE_AUTH_DOMAIN ?? "",
      databaseURL: env.FIREBASE_DATABASE_URL ?? "",
      projectId: env.FIREBASE_PROJECT_ID ?? "",
      appId: env.FIREBASE_APP_ID ?? "",
    },
  };
}

/** Browser side: the settings the layout published, if any. */
export function getRuntimeConfig(): RuntimeConfig | undefined {
  return typeof window === "undefined" ? undefined : window.__FULGENCIO_CONFIG__;
}

/** The settings as an inline script, safe to place in HTML. */
export function runtimeConfigScript(config: RuntimeConfig): string {
  return `window.__FULGENCIO_CONFIG__=${JSON.stringify(config).replace(/</g, "\\u003c")};`;
}
