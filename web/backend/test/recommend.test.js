import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import request from "supertest";
import { createApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { openDatabase } from "../src/db.js";
import { buildRuleIndex } from "../src/ruleIndex.js";
import { recommend } from "../src/ranker.js";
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

const post = (body) => request(app).post("/api/v1/recommend").send(body);
const ids = (res) => res.body.recommendations.map((r) => r.product_id);
const sources = (res) => res.body.recommendations.map((r) => r.source);

test("TC01 giỏ rỗng: toàn bộ từ danh sách phổ biến, fallback_used = true", async () => {
  const res = await post({ cart_items: [] }).expect(200);
  assert.deepEqual(ids(res), [2, 1, 3, 4, 6]);
  assert.ok(sources(res).every((s) => s === "popular"));
  assert.equal(res.body.fallback_used, true);
  assert.equal(res.body.config_id, "toy_a");
  assert.equal(typeof res.body.latency_ms, "number");
});

test("TC02 giỏ [Butter]: Bread đứng đầu, nguồn luật, có bằng chứng của luật", async () => {
  const res = await post({ cart_items: [4] }).expect(200);
  const first = res.body.recommendations[0];
  assert.equal(first.product_id, 2);
  assert.equal(first.source, "rule");
  assert.deepEqual(first.evidence.antecedent, [4]);
  assert.deepEqual(first.evidence.consequent, [2]);
  assert.equal(first.evidence.confidence, 1);
  assert.equal(first.evidence.lift, 1.2);
  assert.equal(first.evidence.support_count, 2);
  assert.ok(Math.abs(first.score - 1 * Math.log2(2.2) * Math.log10(3)) < 1e-12);   // w(r) cua (3.7)
});

test("TC03 giỏ không khớp luật nào: dùng danh sách phổ biến", async () => {
  const res = await post({ cart_items: [5] }).expect(200);
  assert.equal(res.body.fallback_used, true);
  assert.ok(sources(res).every((s) => s === "popular"));
});

test("TC04 mã sản phẩm không có trong danh mục được báo lại, không lỗi", async () => {
  const res = await post({ cart_items: [999999] }).expect(200);
  assert.deepEqual(res.body.unknown_items, [999999]);
  assert.equal(res.body.fallback_used, true);
});

test("TC04b giỏ gồm sản phẩm hiếm và mã lạ: gợi ý từ danh sách phổ biến", async () => {
  const res = await post({ cart_items: [5, 999999] }).expect(200);
  assert.deepEqual(res.body.unknown_items, [999999]);
  assert.ok(sources(res).every((s) => s === "popular"));
  assert.ok(!ids(res).includes(5));
});

test("TC05 mã trùng trong giỏ được loại, sản phẩm trong giỏ không được gợi ý", async () => {
  const res = await post({ cart_items: [2, 2] }).expect(200);
  assert.ok(!ids(res).includes(2));
  assert.equal(res.body.recommendations[0].product_id, 4);      // Bread -> Butter
});

test("TC06 phần tử sai kiểu bị từ chối với 422", async () => {
  const res = await post({ cart_items: ["abc"] }).expect(422);
  assert.equal(res.body.error.code, "VALIDATION_ERROR");
  await post({ cart_items: [1.5] }).expect(422);
  await post({ cart_items: [-3] }).expect(422);
  await post({}).expect(422);
});

test("TC07 top_n ngoài khoảng bị từ chối với 422", async () => {
  await post({ cart_items: [4], top_n: 1000 }).expect(422);
  await post({ cart_items: [4], top_n: 0 }).expect(422);
});

test("TC08 không bao giờ gợi ý sản phẩm đã có trong giỏ", async () => {
  for (const cart of [[2], [1, 2], [1, 2, 3, 4], [6, 2]]) {
    const res = await post({ cart_items: cart, top_n: 5 }).expect(200);
    assert.ok(ids(res).every((id) => !cart.includes(id)), `giỏ ${cart}`);
    assert.equal(new Set(ids(res)).size, ids(res).length);
  }
});

test("TC09 lấp đầy: [Butter] với top_n 4 trả đủ 4, đầu tiên từ luật, còn lại phổ biến", async () => {
  const res = await post({ cart_items: [4], top_n: 4 }).expect(200);
  assert.deepEqual(ids(res), [2, 1, 3, 6]);
  assert.deepEqual(sources(res), ["rule", "popular", "popular", "popular"]);
  assert.equal(res.body.fallback_used, false);
});

test("luật hai tiền đề {Bread, Milk} → Eggs được kích hoạt", async () => {
  const res = await post({ cart_items: [1, 2] }).expect(200);
  const eggs = res.body.recommendations.find((r) => r.product_id === 3);
  assert.equal(eggs.source, "rule");
  assert.deepEqual(eggs.evidence.antecedent, [1, 2]);
});

test("giỏ quá 100 mã bị từ chối, thân yêu cầu không phải JSON trả 400", async () => {
  const many = Array.from({ length: 101 }, (_, i) => i + 1);
  await post({ cart_items: many }).expect(422);
  const res = await request(app).post("/api/v1/recommend").set("Content-Type", "application/json").send("{oops")
    .expect(400);
  assert.equal(res.body.error.code, "INVALID_JSON");
});

test("ba cách tổng hợp điểm của mục 3.7.1 trên hai luật cùng hệ quả", () => {
  const rules = [
    { antecedent: [10], consequent: 12, supportCount: 120, support: 0.1, confidence: 0.5, lift: 2.0 },
    { antecedent: [11], consequent: 12, supportCount: 300, support: 0.1, confidence: 0.4, lift: 1.5 },
  ];
  const index = buildRuleIndex(rules);
  const expected = { conf: 0.5, lift: 2.0, conf_lift: 1.0, weighted_max: 1.6506, weighted_sum: 2.9612, noisy_or: 0.7 };
  for (const [scoring, value] of Object.entries(expected)) {
    const { items } = recommend({ cart: [10, 11], topN: 5, index, popular: [], scoring });
    assert.equal(items.length, 1);
    assert.ok(Math.abs(items[0].score - value) < 1e-4, `${scoring}: ${items[0].score}`);
  }
});

test("phân xử hòa: confidence giảm, support_count giảm, product_id tăng", () => {
  const rule = (consequent, supportCount, confidence) =>
    ({ antecedent: [30], consequent, supportCount, support: 0.1, confidence, lift: 2.0 });
  const index = buildRuleIndex([rule(24, 50, 0.3), rule(23, 50, 0.6), rule(22, 80, 0.6), rule(21, 50, 0.6)]);
  const { items } = recommend({ cart: [30], topN: 4, index, popular: [], scoring: "lift" });
  assert.deepEqual(items.map((i) => i.productId), [22, 21, 23, 24]);
});

test("luật có lift ≤ 1 không được dùng để gợi ý", () => {
  const rule = (consequent, confidence, lift) =>
    ({ antecedent: [40], consequent, supportCount: 50, support: 0.1, confidence, lift });
  const index = buildRuleIndex([rule(41, 0.8, 0.9), rule(42, 0.7, 1.0), rule(43, 0.2, 1.5)]);
  const { items, fallbackUsed } = recommend({ cart: [40], topN: 5, index, popular: [], scoring: "conf" });
  assert.deepEqual(items.map((i) => i.productId), [43]);
  assert.equal(fallbackUsed, false);
});

test("giỏ chỉ khớp luật có lift ≤ 1 thì dùng danh sách phổ biến", () => {
  const index = buildRuleIndex([{ antecedent: [50], consequent: 51, supportCount: 50, support: 0.1, confidence: 0.9, lift: 0.9 }]);
  const popular = [{ productId: 52, score: 0.2 }];
  const { items, fallbackUsed } = recommend({ cart: [50], topN: 2, index, popular, scoring: "weighted_sum" });
  assert.deepEqual(items.map((i) => [i.productId, i.source]), [[52, "popular"]]);
  assert.equal(fallbackUsed, true);
});

test("luật bằng chứng khi hòa giá trị và confidence: support_count lớn hơn", () => {
  const rules = [
    { antecedent: [60], consequent: 62, supportCount: 40, support: 0.1, confidence: 0.5, lift: 2.0 },
    { antecedent: [61], consequent: 62, supportCount: 90, support: 0.2, confidence: 0.5, lift: 2.0 },
  ];
  const { items } = recommend({ cart: [60, 61], topN: 1, index: buildRuleIndex(rules), popular: [], scoring: "lift" });
  assert.deepEqual(items[0].rule.antecedent, [61]);
  assert.equal(items[0].rule.supportCount, 90);
});
