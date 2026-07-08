import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "node:path";

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 5173,
    proxy: {
      // Forward API + generated-file requests to the FastAPI backend during
      // development so the frontend can call relative paths like "/agent".
      "/agent": "http://127.0.0.1:8000",
      "/history": "http://127.0.0.1:8000",
      "/health": "http://127.0.0.1:8000",
      "/files": "http://127.0.0.1:8000",
    },
  },
});
