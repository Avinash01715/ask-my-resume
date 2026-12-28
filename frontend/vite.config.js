import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // Forward /chat requests to the FastAPI backend during development
    proxy: {
      "/chat": "http://127.0.0.1:8000",
    },
  },
});
