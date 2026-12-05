-- Luoc do kho luat BasketRec. Notebook thuc nghiem dung tep nay de xuat basketrec.db,
-- backend dung lai de dung CSDL kiem thu; sua o day la sua cho ca hai phia.

CREATE TABLE departments (
  department_id INTEGER PRIMARY KEY,
  department TEXT NOT NULL,
  department_vi TEXT NOT NULL
);

CREATE TABLE aisles (
  aisle_id INTEGER PRIMARY KEY,
  aisle TEXT NOT NULL
);

-- train_count: so don chua san pham trong du lieu khai pha cua mo hinh cuoi; in_vocab: 1 neu thuoc vocabulary
CREATE TABLE products (
  product_id INTEGER PRIMARY KEY,
  product_name TEXT NOT NULL,
  aisle_id INTEGER NOT NULL REFERENCES aisles (aisle_id),
  department_id INTEGER NOT NULL REFERENCES departments (department_id),
  train_count INTEGER NOT NULL,
  in_vocab INTEGER NOT NULL
);

-- Moi cau hinh la mot bo luat khai pha voi mot cap nguong; dung mot cau hinh co is_default = 1
CREATE TABLE mining_configs (
  config_id TEXT PRIMARY KEY,
  algorithm TEXT NOT NULL,
  min_support REAL NOT NULL,
  min_confidence REAL NOT NULL,
  max_len INTEGER NOT NULL,
  vocab_size INTEGER NOT NULL,
  n_transactions INTEGER NOT NULL,
  scoring TEXT NOT NULL,
  n_rules INTEGER NOT NULL,
  is_default INTEGER NOT NULL DEFAULT 0,
  description TEXT,
  created_at TEXT NOT NULL
);

-- antecedent_key: cac product_id tang dan noi bang dau phay; consequent_key: product_id cua he qua
CREATE TABLE rules (
  rule_id INTEGER PRIMARY KEY,
  config_id TEXT NOT NULL REFERENCES mining_configs (config_id),
  antecedent_key TEXT NOT NULL,
  consequent_key TEXT NOT NULL,
  antecedent_len INTEGER NOT NULL,
  support_count INTEGER NOT NULL,
  support REAL NOT NULL,
  confidence REAL NOT NULL,
  lift REAL NOT NULL
);

CREATE INDEX idx_rules_config_antecedent ON rules (config_id, antecedent_key);

-- Danh sach pho bien dung de lap day goi y, rank = 1 la san pham pho bien nhat
CREATE TABLE popular_items (
  config_id TEXT NOT NULL REFERENCES mining_configs (config_id),
  rank INTEGER NOT NULL,
  product_id INTEGER NOT NULL REFERENCES products (product_id),
  count INTEGER NOT NULL,
  PRIMARY KEY (config_id, rank)
);
