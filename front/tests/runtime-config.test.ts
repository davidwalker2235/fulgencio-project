import { afterEach, expect, it, vi } from "vitest";
import { apiBaseUrl } from "../app/services/photoApi";
import { readRuntimeConfig, runtimeConfigScript } from "../app/runtimeConfig";

afterEach(() => {
  delete window.__FULGENCIO_CONFIG__;
  vi.unstubAllEnvs();
});

it("reads the settings from the environment at runtime", () => {
  vi.stubEnv("API_URL", "/api");
  vi.stubEnv("FIREBASE_DATABASE_URL", "https://example.firebasedatabase.app");
  const config = readRuntimeConfig();
  expect(config.apiUrl).toBe("/api");
  expect(config.firebase.databaseURL).toBe("https://example.firebasedatabase.app");
  expect(config.firebase.apiKey).toBe("");
});

it("uses the published API URL, without a trailing slash", () => {
  window.__FULGENCIO_CONFIG__ = { ...readRuntimeConfig(), apiUrl: "/api/" };
  expect(apiBaseUrl()).toBe("/api");
});

it("falls back to port 8000 on the page's host when no API URL is set", () => {
  expect(apiBaseUrl()).toBe(`http://${window.location.hostname}:8000`);
});

it("publishes the settings as a script that can't close its own tag", () => {
  const config = { ...readRuntimeConfig(), apiUrl: "</script><script>alert(1)" };
  expect(runtimeConfigScript(config)).not.toContain("</script>");
});
