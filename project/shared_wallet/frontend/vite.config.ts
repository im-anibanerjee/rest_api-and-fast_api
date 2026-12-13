import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// the dev server must be on port 5173, the only address the backend's cors setting allows;
// strictPort makes vite stop with an error instead of quietly moving to 5174 (react doc 07 section 2)
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
});
