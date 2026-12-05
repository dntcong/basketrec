import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import express from "express";
import swaggerUi from "swagger-ui-express";
import YAML from "yaml";
import { createCatalog } from "./catalog.js";
import { loadModel } from "./ruleIndex.js";
import { configsRouter } from "./routes/configs.js";
import { productsRouter } from "./routes/products.js";
import { recommendRouter } from "./routes/recommend.js";
import { rulesRouter } from "./routes/rules.js";
import { systemRouter } from "./routes/system.js";
import { errorHandler, notFound } from "./validation.js";

const OPENAPI_PATH = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "openapi.yaml");

// Cau hinh luat mac dinh (is_default = 1) duoc nap khi khoi dong
function defaultConfigId(db) {
  const row = db.prepare("SELECT config_id FROM mining_configs WHERE is_default = 1").get();
  if (!row) throw new Error("Kho luật không có cấu hình mặc định (is_default = 1)");
  return row.config_id;
}

export function createApp({ config, db }) {
  const app = express();
  app.disable("x-powered-by");
  app.use(express.json({ limit: config.jsonBodyLimit }));

  // Mo hinh cua tung cau hinh chi nap mot lan; trang thai dung chung giu mo hinh dang phuc vu
  const models = new Map();
  const getModel = (configId) => {
    if (!models.has(configId)) {
      const model = loadModel(db, configId);
      if (!model) return null;
      models.set(configId, model);
    }
    return models.get(configId);
  };
  const state = { model: getModel(defaultConfigId(db)) };
  const catalog = createCatalog(db, config.imagesDir, config.imagesPrefix, config.pageSize);
  const knownIds = new Set(db.prepare("SELECT product_id FROM products").pluck().all());

  app.use(config.apiPrefix, systemRouter({ db, state }));
  app.use(config.apiPrefix, productsRouter({ catalog, state, config }));
  app.use(config.apiPrefix, recommendRouter({ state, catalog, config, knownIds }));
  app.use(config.apiPrefix, rulesRouter({ state, catalog, config }));
  app.use(config.apiPrefix, configsRouter({ db, state, getModel }));

  const spec = YAML.parse(fs.readFileSync(OPENAPI_PATH, "utf8"));
  app.get(config.openapiPath, (req, res) => res.json(spec));
  app.use(config.docsPath, swaggerUi.serve, swaggerUi.setup(spec, { customSiteTitle: "BasketRec API" }));
  app.use(config.apiRoot, (req, res, next) => next(notFound(`Không có API ${req.method} ${req.originalUrl}`)));

  app.use(config.imagesPrefix, express.static(config.imagesDir, { maxAge: config.imageCacheMaxAge, fallthrough: false }));

  // Giao dien React da build (neu co): phuc vu tep tinh; duong dan khong co dau cham la duong dan cua giao dien
  // nen tra index.html de tai lai trang van dung. API va anh da tra loi o tren nen khong bi che.
  const indexHtml = path.join(config.staticDir, "index.html");
  if (fs.existsSync(indexHtml)) {
    app.use(express.static(config.staticDir, { index: false }));
    app.get(/^\/[^.]*$/, (req, res) => res.sendFile(indexHtml));
  }
  app.use(errorHandler);
  return app;
}
