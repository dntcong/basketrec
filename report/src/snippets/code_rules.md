Code: Sinh luật từ tập mục phổ biến (experiments/src/01_basketrec_experiments.py) {#code:rules-impl}
```python
def generate_rules(itemsets: dict, n_transactions: int, min_confidence: float,
                   min_lift: float = 1.0) -> pd.DataFrame:
    """Luat X -> y tu cac tap pho bien; mac dinh chi giu luat co lift > 1."""
    rows = []
    for z, count in itemsets.items():
        if len(z) < 2:
            continue
        for pos, y in enumerate(z):
            x = z[:pos] + z[pos + 1:]
            confidence = count / itemsets[x]
            lift = count * n_transactions / (itemsets[x] * itemsets[(y,)])
            if confidence >= min_confidence and lift > min_lift:
                rows.append((x, y, count, count / n_transactions, confidence, lift))
    return pd.DataFrame(rows, columns=RULE_COLUMNS)
```
