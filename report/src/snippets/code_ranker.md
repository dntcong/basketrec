Code: Thuật toán 3.1 trong dịch vụ gợi ý (web/backend/src/ranker.js) {#code:ranker-full}
```js
// Thuat toan 3.1: loc luat kich hoat (3.2), tinh diem theo ham diem, phan xu hoa, lap day bang san pham pho bien (3.10).
// Cai dat giong RuleRecommender trong notebook thuc nghiem de ket qua web trung voi ket qua danh gia.
const MODE = {
  conf: "max",
  lift: "max",
  conf_lift: "max",
  weighted_max: "max",
  weighted_sum: "sum",
  noisy_or: "noisy_or",
};

// Dong gop cua mot luat: w(r) cua (3.7) cho weighted_*, confidence cho noisy-OR (3.9)
export function ruleValue(scoring, rule) {
  switch (scoring) {
    case "conf":
    case "noisy_or":
      return rule.confidence;
    case "lift":
      return rule.lift;
    case "conf_lift":
      return rule.confidence * rule.lift;
    default:
      return rule.confidence * Math.log2(1 + rule.lift) * Math.log10(1 + rule.supportCount);
  }
}

// Luat dong gop lon nhat (hoa thi confidence, roi support_count lon hon) la bang chung cua san pham
function isStronger(value, rule, entry) {
  if (value !== entry.value) return value > entry.value;
  if (rule.confidence !== entry.rule.confidence) return rule.confidence > entry.rule.confidence;
  return rule.supportCount > entry.rule.supportCount;
}

function byRank(a, b) {
  return b.score - a.score
    || b.rule.confidence - a.rule.confidence
    || b.rule.supportCount - a.rule.supportCount
    || a.productId - b.productId;
}

export function recommend({ cart, topN, index, popular, scoring }) {
  const mode = MODE[scoring];
  if (!mode) throw new Error(`Hàm điểm không được hỗ trợ: ${scoring}`);
  const basket = new Set(cart);
  const scores = new Map();
  for (const item of [...basket].sort((a, b) => a - b)) {
    for (const rule of index.byItem.get(item) ?? []) {
      // moi luat chi xet mot lan, tu muc nho nhat cua tien de
      if (rule.antecedent[0] !== item || basket.has(rule.consequent) || rule.lift <= 1) continue;
      if (!rule.antecedent.every((a) => basket.has(a))) continue;
      const value = ruleValue(scoring, rule);
      const entry = scores.get(rule.consequent);
      if (!entry) {
        scores.set(rule.consequent, { acc: mode === "noisy_or" ? 1 - value : value, value, rule });
        continue;
      }
      if (mode === "max") entry.acc = Math.max(entry.acc, value);
      else if (mode === "sum") entry.acc += value;
      else entry.acc *= 1 - value;              // tich (1 - conf) cua noisy-OR
      if (isStronger(value, rule, entry)) {
        entry.value = value;
        entry.rule = rule;
      }
    }
  }
  const items = [...scores.entries()]
    .map(([productId, e]) => ({ productId, score: mode === "noisy_or" ? 1 - e.acc : e.acc, source: "rule", rule: e.rule }))
    .sort(byRank)
    .slice(0, topN);
  const taken = new Set([...basket, ...items.map((i) => i.productId)]);
  for (const { productId, score } of popular) {
    if (items.length >= topN) break;
    if (!taken.has(productId)) {
      items.push({ productId, score, source: "popular", rule: null });
      taken.add(productId);
    }
  }
  return { items, fallbackUsed: scores.size === 0 };
}
```
