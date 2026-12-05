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

const ids = (items) => items.map((item) => item.product_id);

test("tìm theo tên trả về Bread, không phân biệt hoa thường", async () => {
  const res = await request(app).get("/api/v1/products?q=bre").expect(200);
  assert.deepEqual(ids(res.body.items), [2]);
  assert.equal(res.body.total, 1);
  assert.equal(res.body.items[0].name, "Bread");
});

test("trang vượt quá số sản phẩm thì rỗng", async () => {
  const res = await request(app).get("/api/v1/products?page=2").expect(200);
  assert.deepEqual(res.body.items, []);
  assert.equal(res.body.total, 6);
  assert.equal(res.body.page, 2);
});

test("lọc theo ngành hàng, sắp theo độ phổ biến", async () => {
  const res = await request(app).get("/api/v1/products?department_id=1").expect(200);
  assert.deepEqual(ids(res.body.items), [1, 3, 4]);
  assert.equal(res.body.items[0].department, "Sữa và trứng");
});

test("lọc theo quầy hàng", async () => {
  const res = await request(app).get("/api/v1/products?aisle_id=14").expect(200);
  assert.deepEqual(ids(res.body.items), [6]);
});

test("danh sách phổ biến của cấu hình đang dùng", async () => {
  const res = await request(app).get("/api/v1/products/popular?limit=3").expect(200);
  assert.deepEqual(ids(res.body.items), [2, 1, 3]);
});

test("chi tiết sản phẩm và ảnh: ảnh riêng, ảnh quầy hàng hoặc không có", async () => {
  const banana = await request(app).get("/api/v1/products/6").expect(200);
  assert.equal(banana.body.image_url, "/images/products/6.webp");
  const milk = await request(app).get("/api/v1/products/1").expect(200);
  assert.equal(milk.body.image_url, "/images/aisles/10.webp");
  const rare = await request(app).get("/api/v1/products/5").expect(200);
  assert.equal(rare.body.image_url, null);
  assert.equal(rare.body.in_vocab, false);
});

test("sản phẩm không tồn tại trả 404 với mã lỗi", async () => {
  const res = await request(app).get("/api/v1/products/999999").expect(404);
  assert.equal(res.body.error.code, "NOT_FOUND");
});

test("tham số sai kiểu trả 422", async () => {
  const res = await request(app).get("/api/v1/products?page=abc").expect(422);
  assert.equal(res.body.error.code, "VALIDATION_ERROR");
  await request(app).get("/api/v1/products/popular?limit=1000").expect(422);
});

test("danh sách ngành hàng và quầy hàng", async () => {
  const departments = await request(app).get("/api/v1/departments").expect(200);
  assert.equal(departments.body.items.length, 4);
  assert.deepEqual(departments.body.items.find((d) => d.department_id === 1),
    { department_id: 1, name: "Sữa và trứng", name_en: "dairy eggs", n_products: 3 });
  const aisles = await request(app).get("/api/v1/aisles").expect(200);
  assert.equal(aisles.body.items.length, 6);
  const dairy = await request(app).get("/api/v1/aisles?department_id=1").expect(200);
  assert.deepEqual(dairy.body.items.map((a) => a.name), ["butter", "eggs", "milk"]);   // sap theo ten
});

test("loadConfig báo lỗi kèm đường dẫn khi thiếu tệp CSDL", () => {
  assert.throws(() => loadConfig({ DB_PATH: "khong_co/basketrec.db" }), /khong_co[\\/]basketrec\.db/);
});
