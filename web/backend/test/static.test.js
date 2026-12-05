import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, before, test } from "node:test";
import request from "supertest";
import { createApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { openDatabase } from "../src/db.js";
import { buildFixtureDb } from "./fixtures/buildFixtureDb.js";

const MARKER = "<title>BasketRec test build</title>";
let fixture;
let db;
let distDir;
let emptyDir;
let app;
let appWithoutBuild;

before(() => {
  fixture = buildFixtureDb();
  distDir = fs.mkdtempSync(path.join(os.tmpdir(), "basketrec-dist-"));
  fs.mkdirSync(path.join(distDir, "assets"));
  fs.writeFileSync(path.join(distDir, "index.html"), `<!doctype html>${MARKER}<div id="root"></div>`);
  fs.writeFileSync(path.join(distDir, "assets", "app.js"), "console.log('basketrec');");
  emptyDir = fs.mkdtempSync(path.join(os.tmpdir(), "basketrec-nodist-"));
  const env = { DB_PATH: fixture.dbPath, IMAGES_DIR: fixture.imagesDir };
  db = openDatabase(fixture.dbPath);
  app = createApp({ config: loadConfig({ ...env, STATIC_DIR: distDir }), db });
  appWithoutBuild = createApp({ config: loadConfig({ ...env, STATIC_DIR: emptyDir }), db });
});

after(() => {
  db.close();
  fixture.cleanup();
  fs.rmSync(distDir, { recursive: true, force: true });
  fs.rmSync(emptyDir, { recursive: true, force: true });
});

test("trang chủ trả index.html của bản build", async () => {
  const res = await request(app).get("/").expect(200);
  assert.match(res.headers["content-type"], /html/);
  assert.ok(res.text.includes(MARKER));
});

test("tệp tĩnh có thật được phục vụ đúng loại", async () => {
  const res = await request(app).get("/assets/app.js").expect(200);
  assert.match(res.headers["content-type"], /javascript/);
});

test("đường dẫn của giao diện (tải lại trang) trả index.html", async () => {
  for (const url of ["/admin/rules", "/admin/configs", "/search?q=milk", "/credits"]) {
    const res = await request(app).get(url).expect(200);
    assert.ok(res.text.includes(MARKER), url);
  }
});

test("tệp tĩnh không tồn tại trả 404, không trả index.html", async () => {
  const res = await request(app).get("/assets/missing.js").expect(404);
  assert.ok(!res.text.includes(MARKER));
});

test("API và ảnh không bị trang giao diện che", async () => {
  const api = await request(app).get("/api/v1/khong-co").expect(404);
  assert.equal(api.body.error.code, "NOT_FOUND");
  await request(app).get("/api/v1/health").expect(200);
  const image = await request(app).get("/images/products/khong-co").expect(404);
  assert.ok(!image.text.includes(MARKER));
});

test("không có bản build thì API vẫn chạy, trang chủ trả 404", async () => {
  await request(appWithoutBuild).get("/api/v1/health").expect(200);
  await request(appWithoutBuild).get("/").expect(404);
});

test("đường dẫn ảnh và tài liệu API lấy từ cấu hình", async () => {
  const config = {
    ...loadConfig({ DB_PATH: fixture.dbPath, IMAGES_DIR: fixture.imagesDir, STATIC_DIR: distDir }),
    imagesPrefix: "/media",
    docsPath: "/api/manual",
    openapiPath: "/api/spec.json",
  };
  const custom = createApp({ config, db });
  await request(custom).get("/media/products/6.webp").expect(200);
  const missing = await request(custom).get("/media/products/khong-co").expect(404);
  assert.ok(!missing.text.includes(MARKER));
  const banana = await request(custom).get("/api/v1/products/6").expect(200);
  assert.equal(banana.body.image_url, "/media/products/6.webp");
  const docs = await request(custom).get("/api/manual/").expect(200);
  assert.match(docs.headers["content-type"], /html/);
  const spec = await request(custom).get("/api/spec.json").expect(200);
  assert.ok(spec.body.paths["/recommend"]);
});
