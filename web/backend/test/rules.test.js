import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import request from "supertest";
import { createApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { openDatabase } from "../src/db.js";
import { buildFixtureDb } from "./fixtures/buildFixtureDb.js";

let app;
let db;
let fixture;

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

test("danh sách luật sắp giảm dần theo lift, kèm tên sản phẩm", async () => {
  const res = await request(app).get("/api/v1/rules?sort=lift").expect(200);
  assert.equal(res.body.total, 3);
  const lifts = res.body.items.map((r) => r.lift);
  assert.deepEqual(lifts, [...lifts].sort((a, b) => b - a));
  const top = res.body.items[0];
  assert.deepEqual(top.antecedent.map((p) => p.name), ["Milk", "Bread"]);
  assert.deepEqual(top.consequent, { product_id: 3, name: "Eggs" });
});

test("lọc theo ngưỡng lift và confidence, sắp theo confidence", async () => {
  const byLift = await request(app).get("/api/v1/rules?min_lift=1.25").expect(200);
  assert.deepEqual(byLift.body.items.map((r) => r.consequent.product_id), [3]);
  const byConfidence = await request(app).get("/api/v1/rules?sort=confidence&min_confidence=0.5").expect(200);
  assert.deepEqual(byConfidence.body.items.map((r) => r.confidence), [1, 0.67]);
});

test("tìm luật theo tên sản phẩm ở tiền đề hoặc hệ quả", async () => {
  const res = await request(app).get("/api/v1/rules?q=butter").expect(200);
  assert.equal(res.body.total, 2);
});

test("tham số sắp xếp không hợp lệ trả 422", async () => {
  await request(app).get("/api/v1/rules?sort=abc").expect(422);
});

test("đồ thị luật một tiền đề: limit 2 cho 2 cạnh và các nút tương ứng", async () => {
  const res = await request(app).get("/api/v1/rules/graph?limit=2").expect(200);
  assert.equal(res.body.edges.length, 2);
  assert.deepEqual(res.body.nodes.map((n) => n.id).sort(), [2, 4]);
  assert.ok(res.body.nodes.every((n) => typeof n.name === "string" && typeof n.department === "string"));
  assert.ok(res.body.edges.every((e) => e.lift > 1));
});
