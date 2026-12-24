
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, "./backend", "");

  const token = env.SAKHI_LOCAL_TOKEN;

  if (!token || token.length < 32) {
    throw new Error(
      "Missing SAKHI_LOCAL_TOKEN in backend/.env"
    );
  }

  return {
    plugins: [react()],

    clearScreen: false,

    server: {
      host: "127.0.0.1",
      port: 1420,
      strictPort: true,

      proxy: {
        "/sakhi-api": {
          target: "http://127.0.0.1:8000",
          changeOrigin: true,

          headers: {
            "X-Sakhi-Token": token
          },

          rewrite: (path: string) =>
            path.replace(/^\/sakhi-api/, "")
        }
      }
    },

    envPrefix: ["VITE_", "TAURI_ENV_"]
  };
});
