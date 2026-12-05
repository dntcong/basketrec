import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { once } from "node:events";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import { after, before, test } from "node:test";
import request from "supertest";
import { createApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { openDatabase } from "../src/db.js";
import { buildFixtureDb } from "./fixtures/buildFixtureDb.js";

const HEALTHCHECK_SCRIPT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "src", "healthcheck.js");
const execFileAsync = promisify(execFile);
let app;
let db;
let fixture;

async function healthcheckExitCode(port) {
  try {
    await execFileAsync(process.execPath, [HEALTHCHECK_SCRIPT], { env: { ...process.env, PORT: String(port) } });
    return 0;
  } catch (err) {
    return err.code;
  }
}

before(() => {
  fixture = buildFixtureDb();
  const config = loadConfig({ DB_PATH: fixture.dbPath, IMAGES_DIR: fixture.imagesDir });
  db = openDatabase(config.dbPath);
  app = createApp({ config, db });
});

after(() => {
  db.close();
  fixture.cleanup();
});

test("health trả trạng thái ok", async () => {
  const res = await request(app).get("/api/v1/health").expect(200);
  assert.equal(res.body.status, "ok");
  assert.equal(res.body.active_config, "toy_a");
});

test("stats có cấu hình đang dùng, số luật, số sản phẩm", async () => {
  const res = await request(app).get("/api/v1/stats").expect(200);
  assert.equal(res.body.active_config, "toy_a");
  assert.equal(res.body.n_rules, 3);
  assert.equal(res.body.n_products, 6);
  assert.equal(res.body.n_vocab, 5);
  assert.equal(res.body.scoring, "weighted_max");
});

test("tài liệu Swagger phục vụ dạng HTML, đặc tả OpenAPI dạng JSON", async () => {
  const docs = await request(app).get("/api/docs/").expect(200);
  assert.match(docs.headers["content-type"], /html/);
  const spec = await request(app).get("/api/openapi.json").expect(200);
  assert.ok(spec.body.paths["/recommend"]);
});

test("API không tồn tại trả 404 dạng JSON", async () => {
  const res = await request(app).get("/api/v1/khong-co").expect(404);
  assert.equal(res.body.error.code, "NOT_FOUND");
});

test("kiểm tra sức khỏe của Docker thoát 0 khi máy chủ chạy, 1 khi không vào được", async () => {
  const server = app.listen(0);
  await once(server, "listening");
  const { port } = server.address();
  try {
    assert.equal(await healthcheckExitCode(port), 0);
  } finally {
    server.close();
    await once(server, "close");
  }
  assert.equal(await healthcheckExitCode(port), 1);
});
