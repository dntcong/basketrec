Code: Sinh ứng viên và thuật toán Apriori (experiments/src/01_basketrec_experiments.py) {#code:apriori-impl}
```python
def apriori_gen(level: list[tuple], k: int) -> list[tuple]:
    """C_k tu L_(k-1) da sap tang, cong thuc (2.14)."""
    frequent = set(level)
    by_prefix = defaultdict(list)            # nhom theo k-2 muc dau; muc cuoi tang dan vi level da sap
    for itemset in level:
        by_prefix[itemset[:-1]].append(itemset[-1])
    candidates = []
    for prefix, lasts in by_prefix.items():
        for a, first in enumerate(lasts):
            for second in lasts[a + 1:]:
                candidate = prefix + (first, second)
                # Bo muc cuoi hoac ke cuoi cho lai hai tap vua noi; chi can kiem tra cac tap con con lai
                if all(candidate[:i] + candidate[i + 1:] in frequent for i in range(k - 2)):
                    candidates.append(candidate)
    return candidates


def apriori(transactions: list[tuple], n_items: int, min_count: int, max_len: int,
            deadline: float | None = None) -> dict:
    """Apriori theo Thuat toan 2.1."""
    check_deadline(deadline)
    counts = Counter(i for t in transactions for i in t)
    result = {(i,): c for i, c in sorted(counts.items()) if c >= min_count}
    level = sorted(result)                                      # L_1
    keep = {i for (i,) in level}
    filtered = (tuple(i for i in t if i in keep) for t in transactions)
    data = [t for t in filtered if len(t) >= 2]
    k = 2
    while level and k <= max_len:
        check_deadline(deadline)
        counted = dict.fromkeys(apriori_gen(level, k), 0)      # C_k
        for t in data:
            check_deadline(deadline)
            for subset in combinations(t, k):
                if subset in counted:
                    counted[subset] += 1
        level = sorted(c for c, n in counted.items() if n >= min_count)   # L_k
        result.update((c, counted[c]) for c in level)
        data = [t for t in data if len(t) > k]                  # vong sau chi can giao dich co tu k+1 muc
        k += 1
    return result
```
