Code: Độ đo xếp hạng và bootstrap ghép cặp (experiments/src/01_basketrec_experiments.py) {#code:metrics-impl}
```python
def query_metrics(items: list, targets: frozenset, ks) -> dict:
    hits = [1 if y in targets else 0 for y in items]
    out = {}
    for k in ks:
        top = hits[:k]
        dcg = sum(h / math.log2(r + 2) for r, h in enumerate(top))
        idcg = sum(1 / math.log2(r + 2) for r in range(min(k, len(targets))))
        out[f"P@{k}"], out[f"R@{k}"] = sum(top) / k, sum(top) / len(targets)
        out[f"HR@{k}"], out[f"NDCG@{k}"] = float(any(top)), dcg / idcg
    return out


def paired_bootstrap(a, b, n_resamples: int, ci: float, seed: int) -> dict:
    """Bootstrap ghep cap (4.4): trung binh chenh lech a - b va khoang tin cay phan vi."""
    diff = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    rng = np.random.default_rng(seed)
    means = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(n_resamples)])
    low, high = np.percentile(means, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    return {"mean_diff": float(diff.mean()), "low": float(low), "high": float(high)}
```
