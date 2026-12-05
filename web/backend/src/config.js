// Cau hinh backend. Moi gia tri mac dinh chi dat o day; bien moi truong (xem web/.env.example) ghi de khi can.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const WEB_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");

export const DEFAULTS = Object.freeze({
  port: 8080,
  dbPath: path.join(WEB_DIR, "data", "basketrec.db"),
  staticDir: path.join(WEB_DIR, "frontend", "dist"),
  imagesDir: path.join(WEB_DIR, "data", "images"),
  apiRoot: "/api",                 // moi duong dan bat dau bang day deu la API, loi tra dang JSON
  apiPrefix: "/api/v1",
  docsPath: "/api/docs",           // trang Swagger UI
  openapiPath: "/api/openapi.json",
  imagesPrefix: "/images",         // duong dan cong khai cua thu muc anh
  defaultTopN: 10,
  maxTopN: 50,
  maxCartItems: 100,
  pageSize: 24,
  maxQueryLength: 100,
  defaultGraphEdges: 40,
  maxGraphEdges: 200,
  jsonBodyLimit: "100kb",
  imageCacheMaxAge: "7d",
});

export function loadConfig(env = process.env) {
  const port = env.PORT === undefined ? DEFAULTS.port : Number(env.PORT);
  if (!Number.isInteger(port) || port <= 0 || port > 65535) {
    throw new Error(`Cổng PORT không hợp lệ: ${env.PORT}`);
  }
  const config = {
    ...DEFAULTS,
    port,
    dbPath: path.resolve(env.DB_PATH ?? DEFAULTS.dbPath),
    staticDir: path.resolve(env.STATIC_DIR ?? DEFAULTS.staticDir),
    imagesDir: path.resolve(env.IMAGES_DIR ?? DEFAULTS.imagesDir),
  };
  if (!fs.existsSync(config.dbPath)) {
    throw new Error(`Không tìm thấy tệp CSDL kho luật: ${config.dbPath}`);
  }
  return config;
}
