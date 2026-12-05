// Dung CSDL kiem thu nho tu chinh luoc do web/data/schema.sql (cung luoc do voi kho luat that).
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import Database from "better-sqlite3";

const SCHEMA_PATH = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "data", "schema.sql");

// 1 Milk, 2 Bread, 3 Eggs, 4 Butter, 5 Rare Item (ngoai vocabulary), 6 Banana
const DEPARTMENTS = [
  [1, "dairy eggs", "Sữa và trứng"],
  [2, "bakery", "Bánh mì, bánh ngọt"],
  [3, "produce", "Rau củ quả"],
  [4, "other", "Khác"],
];
const AISLES = [[10, "milk"], [11, "bread"], [12, "eggs"], [13, "butter"], [14, "fresh fruits"], [15, "other"]];
const PRODUCTS = [
  [1, "Milk", 10, 1, 40, 1],
  [2, "Bread", 11, 2, 50, 1],
  [3, "Eggs", 12, 1, 30, 1],
  [4, "Butter", 13, 1, 20, 1],
  [5, "Rare Item", 15, 4, 1, 0],
  [6, "Banana", 14, 3, 10, 1],
];
const CONFIGS = [
  ["toy_a", "fpgrowth", 0.3, 0.3, 3, 5, 6, "weighted_max", 3, 1, "Cấu hình mặc định của dữ liệu ví dụ"],
  ["toy_b", "fpgrowth", 0.3, 0.6, 3, 5, 6, "weighted_max", 1, 0, "Cấu hình đối chứng của dữ liệu ví dụ"],
];
// config_id, antecedent_key, consequent_key, antecedent_len, support_count, support, confidence, lift
const RULES = [
  ["toy_a", "4", "2", 1, 2, 2 / 6, 1.0, 1.2],
  ["toy_a", "2", "4", 1, 2, 2 / 6, 0.4, 1.2],
  ["toy_a", "1,2", "3", 2, 2, 2 / 6, 0.67, 1.33],
  ["toy_b", "3", "1", 1, 2, 2 / 6, 0.67, 1.0001],
];
const POPULAR = [[2, 50], [1, 40], [3, 30], [4, 20], [6, 10]];

export function buildFixtureDb() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "basketrec-test-"));
  const dbPath = path.join(dir, "fixture.db");
  const imagesDir = path.join(dir, "images");
  fs.mkdirSync(path.join(imagesDir, "products"), { recursive: true });
  fs.mkdirSync(path.join(imagesDir, "aisles"), { recursive: true });
  fs.writeFileSync(path.join(imagesDir, "products", "6.webp"), "");      // Banana co anh rieng
  fs.writeFileSync(path.join(imagesDir, "aisles", "10.webp"), "");       // quay sua co anh dai dien

  const db = new Database(dbPath);
  db.exec(fs.readFileSync(SCHEMA_PATH, "utf8"));
  const insert = (sql, rows) => {
    const statement = db.prepare(sql);
    db.transaction(() => rows.forEach((row) => statement.run(row)))();
  };
  insert("INSERT INTO departments VALUES (?, ?, ?)", DEPARTMENTS);
  insert("INSERT INTO aisles VALUES (?, ?)", AISLES);
  insert("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)", PRODUCTS);
  insert("INSERT INTO mining_configs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '2026-11-11T00:00:00')", CONFIGS);
  insert(
    "INSERT INTO rules (config_id, antecedent_key, consequent_key, antecedent_len, support_count, support, confidence, lift) " +
      "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
    RULES,
  );
  for (const configId of ["toy_a", "toy_b"]) {
    insert("INSERT INTO popular_items VALUES (?, ?, ?, ?)", POPULAR.map(([id, count], i) => [configId, i + 1, id, count]));
  }
  db.close();
  return { dbPath, imagesDir, cleanup: () => fs.rmSync(dir, { recursive: true, force: true }) };
}
