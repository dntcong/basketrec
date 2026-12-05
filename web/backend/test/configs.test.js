import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import request from "supertest";
import { createApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { openDatabase } from "../src/db.js";
import { buildFixtureDb } from "./fixtures/buildFixtureDb.js";

let config;
let db;
let fixture;

before(() => {
  fixture = buildFixtureDb();
  config = loadConfig({ DB_PATH: fixture.dbPath, IMAGES_DIR: fixture.imagesDir });
  db = openDatabase(config.dbPath);
});

after(() => {
  db.close();
  fixture.cleanup();
});

test("liệt kê hai cấu hình, cấu hình mặc định đang được dùng", async () => {
  const app = createApp({ config, db });
  const res = await request(app).get("/api/v1/configs").expect(200);
  assert.equal(res.body.active_config, "toy_a");
  assert.deepEqual(res.body.items.map((c) => [c.config_id, c.is_default, c.active]),
    [["toy_a", true, true], ["toy_b", false, false]]);
});

test("kích hoạt cấu hình khác thì gợi ý dùng luật của cấu hình đó", async () => {
  const app = createApp({ config, db });
  const before = await request(app).post("/api/v1/recommend").send({ cart_items: [3] }).expect(200);
  assert.equal(before.body.fallback_used, true);                     // toy_a khong co luat voi tien de Eggs
  const activated = await request(app).post("/api/v1/configs/toy_b/activate").expect(200);
  assert.equal(activated.body.active_config, "toy_b");
  const after = await request(app).post("/api/v1/recommend").send({ cart_items: [3] }).expect(200);
  assert.equal(after.body.config_id, "toy_b");
  assert.equal(after.body.recommendations[0].product_id, 1);
  assert.equal(after.body.recommendations[0].source, "rule");
});

test("cấu hình không tồn tại trả 404; khởi động lại thì quay về cấu hình mặc định", async () => {
  const app = createApp({ config, db });
  const res = await request(app).post("/api/v1/configs/khong_co/activate").expect(404);
  assert.equal(res.body.error.code, "NOT_FOUND");
  const fresh = await request(app).get("/api/v1/configs").expect(200);
  assert.equal(fresh.body.active_config, "toy_a");
});
