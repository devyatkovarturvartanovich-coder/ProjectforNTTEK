import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:4170";

export default defineConfig({
  testDir: "./tests",
  workers: 1,
  reporter: "list",
  use: {
    browserName: "chromium",
    baseURL,
    viewport: { width: 1280, height: 800 },
    permissions: ["clipboard-read", "clipboard-write"],
  },
  webServer: {
    command: "node tests/serve.mjs",
    url: baseURL,
    timeout: 15_000,
  },
});
