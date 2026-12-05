Code: Dựng giao dịch, vocabulary và mã hóa dữ liệu khai phá (experiments/src/01_basketrec_experiments.py) {#code:encoding-impl}
```python
def build_transactions(prior: pd.DataFrame, order_ids) -> dict:
    sub = prior.loc[prior["order_id"].isin(order_ids), ["order_id", "product_id"]]
    sub = sub.sort_values(["order_id", "product_id"])
    oids, pids = sub["order_id"].to_numpy(), sub["product_id"].to_numpy()
    cuts = np.flatnonzero(np.diff(oids)) + 1
    starts, ends = np.r_[0, cuts], np.r_[cuts, len(oids)]
    return {int(oids[s]): tuple(pids[s:e].tolist()) for s, e in zip(starts, ends)}


def build_vocab(transactions: dict, size: int) -> list:
    """Chi nhan giao dich cua du lieu khai pha; tra ve product_id theo tan suat giam dan."""
    counts = Counter(p for t in transactions.values() for p in t)
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [p for p, _ in ranked[:size]]


def encode(transactions: dict, vocab: list) -> tuple[list, int]:
    index = {p: i for i, p in enumerate(vocab)}
    encoded = [tuple(sorted(index[p] for p in transactions[o] if p in index)) for o in sorted(transactions)]
    return encoded, len(encoded)


def prepare_mining_set(transactions: dict, vocab_size: int) -> dict:
    """Du lieu khai pha da ma hoa; chi so san pham cung chinh la thu hang pho bien (0 = pho bien nhat)."""
    vocab = build_vocab(transactions, vocab_size)
    encoded, n = encode(transactions, vocab)
    counts = np.zeros(len(vocab), dtype=np.int64)
    for t in encoded:
        for i in t:
            counts[i] += 1
    return {"vocab": vocab, "index": {p: i for i, p in enumerate(vocab)}, "encoded": encoded, "N": n,
            "counts": counts, "popular": list(range(len(vocab)))}
```
