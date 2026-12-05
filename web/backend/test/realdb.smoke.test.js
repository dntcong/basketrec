// Doi chieu API voi notebook thuc nghiem tren kho luat that (bo qua khi chua co kho luat hoac tep doi chieu).
// Tep doi chieu do web/tools/make_parity_cases.py sinh ra bang chinh ma RuleRecommender cua notebook.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import request from "supertest";
import { createApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { openDatabase } from "../src/db.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REAL_DB = path.resolve(HERE, "..", "..", "data", "basketrec.db");
const PARITY = path.join(HERE, "fixtures", "parity_cases.json");
const SCORE_TOLERANCE = 1e-9;
const skip = fs.existsSync(REAL_DB) && fs.existsSync(PARITY) ? false : "chưa có kho luật thật hoặc tệp đối chiếu";

test("gợi ý của API trùng với notebook thực nghiệm trên kho luật thật", { skip }, async () => {
  const config = loadConfig({ DB_PATH: REAL_DB });
  const db = openDatabase(config.dbPath);
  try {
    const app = createApp({ config, db });
    const parity = JSON.parse(fs.readFileSync(PARITY, "utf8"));
    assert.ok(parity.cases.length > 0);
    for (const { cart, expected } of parity.cases) {
      const res = await request(app).post("/api/v1/recommend").send({ cart_items: cart, top_n: parity.top_n })
        .expect(200);
      assert.equal(res.body.config_id, parity.config_id);
      const got = res.body.recommendations;
      assert.equal(got.length, expected.length, `giỏ ${cart}`);
      got.forEach((item, i) => {
        const want = expected[i];
        const sameScore = Math.abs(item.score - want.score) <= SCORE_TOLERANCE * Math.max(1, Math.abs(want.score));
        assert.equal(item.source, want.source, `giỏ ${cart}, vị trí ${i + 1}`);
        assert.ok(sameScore, `giỏ ${cart}, vị trí ${i + 1}: ${item.score} khác ${want.score}`);
      });
      // cung tap san pham; thu tu chi duoc khac o cac cap hoa diem (diem da kiem tra tung vi tri o tren)
      const sortedIds = (items) => items.map((x) => x.product_id).sort((a, b) => a - b);
      assert.deepEqual(sortedIds(got), sortedIds(expected), `giỏ ${cart}`);
    }
  } finally {
    db.close();
  }
});
