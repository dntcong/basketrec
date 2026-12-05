// Danh muc san pham: tra cuu, tim kiem co phan trang, danh sach pho bien va duong dan anh.
import fs from "node:fs";
import path from "node:path";

const PRODUCT_COLUMNS = `p.product_id, p.product_name, p.aisle_id, a.aisle, p.department_id, d.department,
  d.department_vi, p.train_count, p.in_vocab`;
const PRODUCT_JOIN = "products p JOIN aisles a ON a.aisle_id = p.aisle_id JOIN departments d ON d.department_id = p.department_id";

// Tap ma co anh: <imagesDir>/products/<product_id>.webp va <imagesDir>/aisles/<aisle_id>.webp
function listImageIds(dir) {
  if (!fs.existsSync(dir)) return new Set();
  return new Set(
    fs.readdirSync(dir)
      .filter((name) => name.endsWith(".webp"))
      .map((name) => Number(path.basename(name, ".webp")))
      .filter(Number.isInteger),
  );
}

function escapeLike(text) {
  return text.replace(/[\\%_]/g, (ch) => `\\${ch}`);
}

export function createCatalog(db, imagesDir, imagesPrefix, pageSize) {
  const productImages = listImageIds(path.join(imagesDir, "products"));
  const aisleImages = listImageIds(path.join(imagesDir, "aisles"));
  const byId = db.prepare(`SELECT ${PRODUCT_COLUMNS} FROM ${PRODUCT_JOIN} WHERE p.product_id = ?`);
  const popularStatement = db.prepare(
    `SELECT ${PRODUCT_COLUMNS} FROM popular_items pi
     JOIN products p ON p.product_id = pi.product_id
     JOIN aisles a ON a.aisle_id = p.aisle_id
     JOIN departments d ON d.department_id = p.department_id
     WHERE pi.config_id = ? ORDER BY pi.rank LIMIT ?`,
  );
  const departmentStatement = db.prepare(
    `SELECT d.department_id, d.department_vi AS name, d.department AS name_en, COUNT(p.product_id) AS n_products
     FROM departments d LEFT JOIN products p ON p.department_id = d.department_id
     GROUP BY d.department_id ORDER BY d.department_vi`,
  );
  const aisleStatement = db.prepare("SELECT aisle_id, aisle AS name FROM aisles ORDER BY aisle");
  const aisleByDepartment = db.prepare(
    `SELECT DISTINCT a.aisle_id, a.aisle AS name FROM aisles a JOIN products p ON p.aisle_id = a.aisle_id
     WHERE p.department_id = ? ORDER BY a.aisle`,
  );
  const searchStatements = new Map();

  function imageUrl(product) {
    if (productImages.has(product.product_id)) return `${imagesPrefix}/products/${product.product_id}.webp`;
    if (aisleImages.has(product.aisle_id)) return `${imagesPrefix}/aisles/${product.aisle_id}.webp`;
    return null;
  }

  function toProduct(row) {
    return {
      product_id: row.product_id,
      name: row.product_name,
      aisle_id: row.aisle_id,
      aisle: row.aisle,
      department_id: row.department_id,
      department: row.department_vi,
      department_en: row.department,
      popularity: row.train_count,
      in_vocab: row.in_vocab === 1,
      image_url: imageUrl(row),
    };
  }

  function get(productId) {
    const row = byId.get(productId);
    return row ? toProduct(row) : null;
  }

  function search({ q, departmentId, aisleId, page }) {
    const conditions = [];
    const params = {};
    if (q) {
      conditions.push("p.product_name LIKE @pattern ESCAPE '\\'");
      params.pattern = `%${escapeLike(q)}%`;
    }
    if (departmentId) {
      conditions.push("p.department_id = @departmentId");
      params.departmentId = departmentId;
    }
    if (aisleId) {
      conditions.push("p.aisle_id = @aisleId");
      params.aisleId = aisleId;
    }
    const where = conditions.length ? `WHERE ${conditions.join(" AND ")}` : "";
    if (!searchStatements.has(where)) {
      searchStatements.set(where, {
        count: db.prepare(`SELECT COUNT(*) AS n FROM products p ${where}`),
        rows: db.prepare(
          `SELECT ${PRODUCT_COLUMNS} FROM ${PRODUCT_JOIN} ${where}
           ORDER BY p.train_count DESC, p.product_id LIMIT @limit OFFSET @offset`,
        ),
      });
    }
    const statements = searchStatements.get(where);
    const rows = statements.rows.all({ ...params, limit: pageSize, offset: (page - 1) * pageSize });
    return { items: rows.map(toProduct), total: statements.count.get(params).n, page, page_size: pageSize };
  }

  function popular(configId, limit) {
    return popularStatement.all(configId, limit).map(toProduct);
  }

  const idsByNameStatement = db.prepare("SELECT product_id FROM products WHERE product_name LIKE ? ESCAPE '\\'").pluck();

  // Ma cac san pham co ten chua chuoi tim kiem (dung de loc luat theo ten)
  function idsByName(q) {
    return new Set(idsByNameStatement.all(`%${escapeLike(q)}%`));
  }

  function departments() {
    return departmentStatement.all();
  }

  function aisles(departmentId) {
    return departmentId ? aisleByDepartment.all(departmentId) : aisleStatement.all();
  }

  return { get, search, popular, imageUrl, idsByName, departments, aisles };
}
