import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

// Khi chay "npm run dev", cac duong dan /api va /images duoc chuyen toi backend (mac dinh http://localhost:8080,
// doi bang bien VITE_BACKEND_URL trong tep .env.local cua thu muc nay).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "VITE_");
  const backend = env.VITE_BACKEND_URL || "http://localhost:8080";
  return {
    plugins: [react()],
    server: {
      proxy: {
        "/api": backend,
        "/images": backend,
      },
    },
  };
});
