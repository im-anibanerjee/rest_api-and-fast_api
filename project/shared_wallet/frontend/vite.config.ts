import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// the dev server on port 5173, the address the backend's cors setting allows (react doc 07 section 2)
export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
