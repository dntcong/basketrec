Code: Dựng FP-tree và thuật toán FP-Growth (experiments/src/01_basketrec_experiments.py) {#code:fpgrowth-impl}
```python
class FPNode:
    """Nut FP-tree: muc, so dem, nut cha va cac nut con theo muc."""
    __slots__ = ("item", "count", "parent", "children")

    def __init__(self, item: int | None, parent: "FPNode | None"):
        self.item, self.count, self.parent, self.children = item, 0, parent, {}


def build_fptree(paths: list, min_count: int) -> tuple[dict, dict]:
    """Dung FP-tree tu danh sach (duong muc, so lan). Tra ve bang header {muc: cac nut} va so dem cac muc
    pho bien."""
    counts = defaultdict(int)
    for items, n in paths:
        for i in items:
            counts[i] += n
    frequent = {i: c for i, c in counts.items() if c >= min_count}
    rank = {i: r for r, i in enumerate(sorted(frequent, key=lambda i: (-frequent[i], i)))}
    root, header = FPNode(None, None), defaultdict(list)
    for items, n in paths:
        node = root
        for i in sorted((i for i in items if i in rank), key=rank.__getitem__):
            child = node.children.get(i)
            if child is None:
                child = node.children[i] = FPNode(i, node)
                header[i].append(child)
            child.count += n
            node = child
    return header, frequent


def fpgrowth(transactions: list[tuple], n_items: int, min_count: int, max_len: int,
             deadline: float | None = None) -> dict:
    """FP-Growth theo Thuat toan 2.2, khong sinh ung vien."""
    check_deadline(deadline)
    result = {}

    def mine(header: dict, frequent: dict, suffix: tuple) -> None:
        for item in sorted(frequent, key=lambda i: (frequent[i], -i)):   # tan suat tang dan
            check_deadline(deadline)
            itemset = suffix + (item,)
            result[tuple(sorted(itemset))] = frequent[item]
            if len(itemset) < max_len:
                base = []                                       # co so mau dieu kien cua item
                for node in header[item]:
                    path, parent = [], node.parent
                    while parent.item is not None:
                        path.append(parent.item)
                        parent = parent.parent
                    if path:
                        base.append((path, node.count))
                sub_header, sub_frequent = build_fptree(base, min_count)
                if sub_frequent:
                    mine(sub_header, sub_frequent, itemset)

    mine(*build_fptree([(t, 1) for t in transactions], min_count), ())
    return result
```
