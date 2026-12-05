// Chi muc nguoc (3.1): moi san pham tro toi cac luat co san pham do trong tien de.
export function buildRuleIndex(rules) {
  const byItem = new Map();
  for (const rule of rules) {
    const normalized = { ...rule, antecedent: [...rule.antecedent].sort((a, b) => a - b) };
    for (const item of normalized.antecedent) {
      if (!byItem.has(item)) byItem.set(item, []);
      byItem.get(item).push(normalized);
    }
  }
  return { byItem, count: rules.length };
}

// Mo hinh phuc vu cua mot cau hinh: chi muc luat, ham diem va danh sach pho bien (pop = sigma({y}) / N, (3.11))
export function loadModel(db, configId) {
  const config = db.prepare("SELECT config_id, scoring, n_transactions FROM mining_configs WHERE config_id = ?")
    .get(configId);
  if (!config) return null;
  const rules = db.prepare(
    `SELECT rule_id, antecedent_key, consequent_key, support_count, support, confidence, lift
     FROM rules WHERE config_id = ? ORDER BY rule_id`,
  ).all(configId).map((row) => ({
    ruleId: row.rule_id,
    antecedent: row.antecedent_key.split(",").map(Number),
    consequent: Number(row.consequent_key),
    supportCount: row.support_count,
    support: row.support,
    confidence: row.confidence,
    lift: row.lift,
  }));
  const popular = db.prepare("SELECT product_id, count FROM popular_items WHERE config_id = ? ORDER BY rank")
    .all(configId)
    .map((row) => ({ productId: row.product_id, score: row.count / config.n_transactions }));
  return { configId, scoring: config.scoring, index: buildRuleIndex(rules), popular, rules };
}
