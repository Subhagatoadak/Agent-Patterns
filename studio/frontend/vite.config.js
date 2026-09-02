import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // bind 0.0.0.0 - required so Docker's published port can reach the dev server
    port: 5173,
    strictPort: true,
    watch: {
      // Bind-mounted volumes (Docker Desktop on macOS/Windows) often don't
      // deliver native filesystem change events - polling is the reliable
      // fallback. Only enabled inside the container (see docker-compose.yml).
      usePolling: process.env.VITE_DOCKER === "true",
    },
  },
});
