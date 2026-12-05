// Loi phia may khach (than yeu cau, duong dan, kieu noi dung) phai tra dung ma 4xx kem the loi JSON, khong tra 500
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
let logged;
const originalConsoleError = console.error;

before(() => {
  fixture = buildFixtureDb();
  const config = loadConfig({ DB_PATH: fixture.dbPath, IMAGES_DIR: fixture.imagesDir });
  db = openDatabase(config.dbPath);
  app = createApp({ config, db });
  console.error = (...args) => { logged.push(args); };
});

after(() => {
  console.error = originalConsoleError;
  db.close();
  fixture.cleanup();
});

function expectClientError(res, status, code) {
  assert.equal(res.status, status);
  assert.match(res.headers["content-type"], /json/);
  assert.equal(res.body.error.code, code);
  assert.equal(logged.length, 0, "lỗi phía máy khách không được ghi stack trace vào log");
}

test("bảng mã ký tự không hỗ trợ trả 415", async () => {
  logged = [];
  const res = await request(app).post("/api/v1/recommend")
    .set("Content-Type", "application/json; charset=latin1").send('{"cart_items":[4]}');
  expectClientError(res, 415, "UNSUPPORTED_MEDIA_TYPE");
});

test("kiểu nén thân yêu cầu không hỗ trợ trả 415", async () => {
  logged = [];
  const res = await request(app).post("/api/v1/recommend")
    .set("Content-Type", "application/json").set("Content-Encoding", "br2").send('{"cart_items":[4]}');
  expectClientError(res, 415, "UNSUPPORTED_MEDIA_TYPE");
});

test("thân yêu cầu không phải JSON trả 415 thay cho 422", async () => {
  logged = [];
  const res = await request(app).post("/api/v1/recommend")
    .set("Content-Type", "text/plain").send('{"cart_items":[4]}');
  expectClientError(res, 415, "UNSUPPORTED_MEDIA_TYPE");
});

test("đường dẫn ảnh vượt ra ngoài thư mục ảnh trả 403", async () => {
  logged = [];
  const res = await request(app).get("/images/..%2f..%2ffixture.db");
  expectClientError(res, 403, "FORBIDDEN");
});

test("đường dẫn ảnh mã hóa hỏng trả 400", async () => {
  logged = [];
  const res = await request(app).get("/images/%E0%A4%A");
  expectClientError(res, 400, "BAD_REQUEST");
});

test("tham số đường dẫn API mã hóa hỏng trả 400", async () => {
  logged = [];
  const res = await request(app).get("/api/v1/products/%E0%A4%A");
  expectClientError(res, 400, "BAD_REQUEST");
});

test("lỗi 4xx khác của tệp tĩnh giữ nguyên mã trạng thái", async () => {
  logged = [];
  const res = await request(app).get("/images/products/6.webp").set("Range", "bytes=500-");
  expectClientError(res, 416, "BAD_REQUEST");
});

test("đường dẫn API ngoài phiên bản đang phục vụ trả 404 dạng JSON", async () => {
  logged = [];
  const res = await request(app).get("/api/v2/recommend");
  expectClientError(res, 404, "NOT_FOUND");
});
