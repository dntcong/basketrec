# Ve cac hinh minh hoa thuat toan cho Chuong 1-2 (du lieu vi du Bang 2.2, sigma_min = 2).
# Cach dung: python -m report.tools.concept_figures [--out report/assets/concepts]
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "report" / "assets" / "concepts"
SUMMARY = ROOT / "experiments" / "results" / "summary.json"

# Bang mau theo ky nang dataviz (da kiem tra tren nen trang)
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
GRID, AXIS = "#e1e0d9", "#c3c2b7"
BLUE, BLUE_100, BLUE_250 = "#2a78d6", "#cde2fb", "#86b6ef"
ORANGE, ORANGE_100 = "#eb6834", "#fde3d6"
NEUTRAL = "#f0efec"
DPI = 200

BM, S, T, BO = "Bánh mì", "Sữa", "Trứng", "Bơ"
TOY_TRANSACTIONS = [{S, BM, BO}, {S, BM}, {BM, T}, {S, T}, {S, BM, T}, {BM, BO}]
ITEM_ORDER = [BM, S, T, BO]


# ---------- Phan tinh toan ----------

def _count(itemset: frozenset, transactions) -> int:
    return sum(1 for t in transactions if itemset <= t)


def toy_apriori_levels(transactions, min_count: int) -> list[dict]:
    """Moi vong Apriori: ung vien da dem, ung vien bi cat tia (khong can dem), tap pho bien."""
    items = sorted({i for t in transactions for i in t})
    candidates = {frozenset([i]): _count(frozenset([i]), transactions) for i in items}
    frequent = {c: n for c, n in candidates.items() if n >= min_count}
    levels = [{"k": 1, "candidates": candidates, "pruned": set(), "frequent": frequent}]
    k = 2
    while frequent:
        prev = list(frequent)
        joined = {a | b for a in prev for b in prev if len(a | b) == k}
        pruned = {c for c in joined
                  if any(frozenset(s) not in frequent for s in combinations(sorted(c), k - 1))}
        counted = {c: _count(c, transactions) for c in joined - pruned}
        frequent = {c: n for c, n in counted.items() if n >= min_count}
        levels.append({"k": k, "candidates": counted, "pruned": pruned, "frequent": frequent})
        k += 1
    return levels


@dataclass
class FPNode:
    item: str | None
    count: int
    children: dict = field(default_factory=dict)


def build_fp_tree(transactions, min_count: int):
    counts = Counter(i for t in transactions for i in t)
    order = sorted([(i, c) for i, c in counts.items() if c >= min_count], key=lambda x: (-x[1], x[0]))
    rank = {item: r for r, (item, _) in enumerate(order)}
    root = FPNode(None, 0)
    for t in transactions:
        node = root
        for item in sorted((i for i in t if i in rank), key=rank.get):
            child = node.children.setdefault(item, FPNode(item, 0))
            child.count += 1
            node = child
    return order, root


def conditional_pattern_base(root: FPNode, item: str) -> list[tuple[tuple, int]]:
    out = []

    def walk(node, path):
        for child in node.children.values():
            if child.item == item:
                if path:
                    out.append((tuple(path), child.count))
            else:
                walk(child, path + [child.item])

    walk(root, [])
    return out


def ranking_metrics(recs: list, targets: set, k: int) -> dict:
    hits = [1 if r in targets else 0 for r in recs[:k]]
    dcg = sum(h / math.log2(i + 2) for i, h in enumerate(hits))
    idcg = sum(1 / math.log2(i + 2) for i in range(min(k, len(targets))))
    return {"hits": hits, "precision": sum(hits) / k, "recall": sum(hits) / len(targets),
            "hit": int(any(hits)), "dcg": dcg, "idcg": idcg, "ndcg": dcg / idcg if idcg else 0.0}


# ---------- Tien ich ve ----------

def vn(x: float, d: int = 3) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def _setup():
    # Times New Roman thieu mot so ky hieu toan (⊆, ∅, ∪, ⇒): dung Cambria Math lam font du phong
    plt.rcParams.update({"font.family": ["Times New Roman", "Cambria Math", "DejaVu Serif"],
                         "font.size": 11, "text.color": INK, "mathtext.fontset": "stix"})


def _canvas(w_cm: float, h_cm: float):
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_cm)
    ax.set_ylim(0, h_cm)
    ax.axis("off")
    return fig, ax


def _box(ax, x, y, w, h, text, fc="white", ec=AXIS, color=INK, size=10.5, weight="normal", lw=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=lw, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=color,
            weight=weight, zorder=3)


def _arrow(ax, x1, y1, x2, y2, color=INK2, style="-|>", lw=1.1, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11,
                                 color=color, lw=lw, linestyle=ls, zorder=1,
                                 connectionstyle=f"arc3,rad={rad}"))


def _save(fig, name: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


def _label(itemset) -> str:
    return ", ".join(i for i in ITEM_ORDER if i in itemset)


# ---------- Cac hinh ----------

def rule_caption(rule: dict) -> str:
    """Dong giai thich cua Hinh 1.1: luat bang chung va cac chi so tinh tren du lieu khai pha cua mo hinh cuoi."""
    return (f"Giải thích: luật {{{', '.join(rule['antecedent'])}}} → {{{rule['consequent']}}}\n"
            f"mua cùng nhau {rule['support_count']} đơn (support = {rule['support']}),  "
            f"confidence = {rule['confidence']},  lift = {rule['lift']}")


def fig_basket_example(out_dir: Path, rule: dict) -> Path:
    """Gio hang gom dung tien de cua luat bang chung (lay tu summary.json do notebook ghi)."""
    fig, ax = _canvas(16, 6.4)
    ax.text(0.3, 6.0, "Giỏ hàng hiện tại B", weight="bold", size=11.5)
    for i, name in enumerate(rule["antecedent"]):
        _box(ax, 0.3, 4.2 - 1.3 * i, 5.0, 1.0, name)
    _arrow(ax, 5.6, 4.0, 8.0, 4.0)
    ax.text(6.8, 4.35, "BasketRec", ha="center", weight="bold", size=10.5, color=BLUE)
    ax.text(6.8, 3.65, "tra cứu luật\nX ⊆ B", ha="center", va="top", size=10, color=INK2)
    ax.text(8.3, 6.0, "Danh sách gợi ý", weight="bold", size=11.5)
    _box(ax, 8.3, 4.2, 7.4, 1.0, f"{rule['consequent']}    [Theo luật]", fc=BLUE_100, ec=BLUE_250)
    _box(ax, 8.3, 2.9, 7.4, 1.0, "…  (các vị trí còn lại của Top-N)", color=MUTED)
    _box(ax, 0.3, 0.3, 15.4, 1.9, rule_caption(rule), fc=NEUTRAL, ec=GRID, size=10.5)
    return _save(fig, "basket_example", out_dir)


def fig_itemset_lattice(out_dir: Path) -> Path:
    levels = toy_apriori_levels(TOY_TRANSACTIONS, 2)
    counted = {c: n for lv in levels for c, n in lv["candidates"].items()}
    frequent = {c for lv in levels for c in lv["frequent"]}
    fig, ax = _canvas(16, 10.2)
    rows = {k: [frozenset(c) for c in combinations(ITEM_ORDER, k)] for k in range(1, 5)}
    y_of = {1: 8.0, 2: 5.9, 3: 3.8, 4: 1.7}
    widths = {1: 2.6, 2: 2.35, 3: 3.4, 4: 5.2}
    pos = {}
    for k, sets in rows.items():
        n = len(sets)
        gap = (16 - n * widths[k]) / (n + 1)
        for j, s in enumerate(sets):
            pos[s] = (gap + j * (widths[k] + gap), y_of[k])
    top = (8.0 - 0.0, 9.6)
    _box(ax, top[0] - 0.6, top[1], 1.2, 0.5, "∅", size=11)
    for s in rows[1]:
        x, y = pos[s]
        ax.plot([8.0, x + widths[1] / 2], [9.6, y + 0.85], color=GRID, lw=0.8, zorder=0)
    for k in range(1, 4):
        for a in rows[k]:
            for b in rows[k + 1]:
                if a < b:
                    xa, ya = pos[a]
                    xb, yb = pos[b]
                    ax.plot([xa + widths[k] / 2, xb + widths[k + 1] / 2], [ya, yb + 0.85],
                            color=GRID, lw=0.8, zorder=0)
    for k, sets in rows.items():
        for s in sets:
            x, y = pos[s]
            if s in frequent:
                fc, ec, color, note = BLUE_100, BLUE, INK, f"σ = {counted[s]}"
            elif s in counted:
                fc, ec, color, note = ORANGE_100, ORANGE, INK, f"σ = {counted[s]}"
            else:
                fc, ec, color, note = NEUTRAL, AXIS, MUTED, "không đếm"
            _box(ax, x, y, widths[k], 0.85, f"{_label(s)}\n{note}", fc=fc, ec=ec, color=color, size=9.5)
    legend = [(BLUE_100, BLUE, "Phổ biến (σ ≥ 2)"), (ORANGE_100, ORANGE, "Đã đếm, không phổ biến"),
              (NEUTRAL, AXIS, "Bị cắt tỉa theo tính chất Apriori")]
    for x0, (fc, ec, text) in zip([0.3, 4.2, 9.1], legend):
        ax.add_patch(FancyBboxPatch((x0, 0.3), 0.6, 0.4, boxstyle="round,pad=0.02", fc=fc, ec=ec))
        ax.text(x0 + 0.8, 0.5, text, va="center", size=9.5, color=INK2)
    return _save(fig, "itemset_lattice", out_dir)


def _mini_table(ax, x, y_top, title, rows, removed=frozenset(), width=3.0):
    ax.text(x + width / 2, y_top, title, ha="center", va="bottom", weight="bold", size=10.5)
    row_h = 0.48
    for i, (label, count) in enumerate(rows):
        y = y_top - 0.1 - (i + 1) * row_h
        faded = label in removed
        ax.add_patch(plt.Rectangle((x, y), width, row_h, fc=NEUTRAL if faded else "white", ec=AXIS, lw=0.7))
        ax.text(x + 0.12, y + row_h / 2, label, va="center", size=9.5, color=MUTED if faded else INK)
        ax.text(x + width - 0.12, y + row_h / 2, count, va="center", ha="right", size=9.5,
                color=MUTED if faded else INK)
    return y_top - 0.1 - (len(rows) + 1) * row_h


def fig_apriori_steps(out_dir: Path) -> Path:
    lv = toy_apriori_levels(TOY_TRANSACTIONS, 2)
    fig, ax = _canvas(16.5, 8.6)
    order = lambda d: sorted(d.items(), key=lambda kv: (-kv[1], _label(kv[0])))
    c1 = [(_label(s), str(n)) for s, n in order(lv[0]["candidates"])]
    l1 = [(_label(s), str(n)) for s, n in order(lv[0]["frequent"])]
    c2 = [(_label(s), str(n)) for s, n in order(lv[1]["candidates"])]
    rem2 = {_label(s) for s in lv[1]["candidates"] if s not in lv[1]["frequent"]}
    l2 = [(_label(s), str(n)) for s, n in order(lv[1]["frequent"])]
    c3 = ([(_label(s), str(n)) for s, n in order(lv[2]["candidates"])]
          + [(_label(s), "cắt tỉa") for s in sorted(lv[2]["pruned"], key=_label)])
    rem3 = {lab for lab, _ in c3}
    _mini_table(ax, 0.2, 8.1, "C₁ (quét CSDL)", c1, width=2.5)
    _mini_table(ax, 3.4, 8.1, "L₁ (σ ≥ 2)", l1, width=2.5)
    _mini_table(ax, 6.6, 8.1, "C₂ (nối L₁, quét CSDL)", c2, removed=rem2, width=3.4)
    _mini_table(ax, 10.7, 8.1, "L₂ (σ ≥ 2)", l2, width=2.9)
    _mini_table(ax, 6.6, 4.1, "C₃ (nối L₂ rồi cắt tỉa)", c3, removed=rem3, width=4.6)
    for x1, x2 in [(2.75, 3.35), (5.95, 6.55), (10.05, 10.65)]:
        _arrow(ax, x1, 7.2, x2, 7.2)
    _arrow(ax, 12.15, 5.55, 11.3, 3.9, rad=-0.2)
    _box(ax, 12.2, 2.2, 4.0, 0.8, "L₃ = ∅ → dừng", fc=NEUTRAL, ec=GRID, size=10.5)
    _arrow(ax, 11.25, 2.6, 12.15, 2.6)
    ax.text(0.2, 0.75, "Kết quả: 8 tập mục phổ biến (4 tập 1 phần tử, 4 tập 2 phần tử).\n"
                       "Ô màu xám: bị loại vì σ < 2 hoặc bị cắt tỉa trước khi đếm.", size=10, color=INK2)
    return _save(fig, "apriori_steps", out_dir)


def _layout_tree(root: FPNode):
    """Gan toa do (x theo so la, y theo do sau) cho moi nut."""
    coords = {}
    next_x = [0]

    def place(node, depth):
        if not node.children:
            x = next_x[0]
            next_x[0] += 1
        else:
            xs = [place(c, depth + 1) for c in node.children.values()]
            x = (xs[0] + xs[-1]) / 2
        coords[id(node)] = (x, depth)
        return x

    place(root, 0)
    return coords, next_x[0]


def fig_fp_tree(out_dir: Path) -> Path:
    order, root = build_fp_tree(TOY_TRANSACTIONS, 2)
    coords, n_leaves = _layout_tree(root)
    fig, ax = _canvas(16, 9.0)
    x0, xs, y0, ys = 5.4, 2.2, 8.0, 1.85

    def xy(node):
        x, d = coords[id(node)]
        return x0 + x * xs, y0 - d * ys

    nodes_by_item: dict[str, list] = {i: [] for i, _ in order}

    def draw(node):
        px, py = xy(node)
        for child in node.children.values():
            cx, cy = xy(child)
            ax.plot([px, cx], [py - 0.3, cy + 0.3], color=INK2, lw=1.0, zorder=1)
            nodes_by_item[child.item].append(child)
            draw(child)

    draw(root)
    _box(ax, xy(root)[0] - 0.7, xy(root)[1] - 0.3, 1.4, 0.6, "null", fc=NEUTRAL, ec=AXIS)
    # Moi chuoi node-link mot mau theo muc (thu tu mau co dinh cua bang mau phan loai)
    chain_colour = dict(zip([i for i, _ in order], [BLUE, ORANGE, "#1baf7a", "#e87ba4"]))
    for item, nodes in nodes_by_item.items():
        for node in nodes:
            x, y = xy(node)
            _box(ax, x - 0.85, y - 0.3, 1.7, 0.6, f"{item}:{node.count}", fc="white",
                 ec=chain_colour[item], size=10, lw=1.4)
    ax.text(0.2, 8.6, "Bảng header", weight="bold", size=10.5)
    dash = (0, (3, 2))
    for r, (item, count) in enumerate(order):
        hy = 7.7 - r * 0.75
        colour = chain_colour[item]
        _box(ax, 0.2, hy - 0.28, 2.2, 0.56, f"{item} : {count}", ec=colour, size=10, lw=1.4)
        prev = None
        for node in nodes_by_item[item]:
            x, y = xy(node)
            if prev is None:
                _arrow(ax, 2.4, hy, x - 0.85, y, color=colour, lw=0.9, ls=dash, rad=-0.15)
            elif abs(prev[1] - y) < 1e-6:
                # Hai nut cung hang: di vong cung ben duoi hang
                _arrow(ax, prev[0], y - 0.3, x, y - 0.3, color=colour, lw=0.9, ls=dash, rad=0.45)
            else:
                # Len hang tren: tu goc tren phai nut nguon toi goc duoi trai nut dich
                _arrow(ax, prev[0] + 0.4, prev[1] + 0.3, x - 0.6, y - 0.3, color=colour, lw=0.9, ls=dash)
            prev = (x, y)
    ax.text(0.2, 0.75, "Thứ tự sắp xếp: Bánh mì (5) > Sữa (4) > Trứng (3) > Bơ (2).\n"
                       "Nét đứt cùng màu: liên kết nút (node-link) nối các nút của cùng một mục.",
            size=10, color=INK2)
    return _save(fig, "fp_tree", out_dir)


def fig_conditional_tree(out_dir: Path) -> Path:
    _, root = build_fp_tree(TOY_TRANSACTIONS, 2)
    base = conditional_pattern_base(root, BO)
    cond = Counter()
    for path, n in base:
        for item in path:
            cond[item] += n
    fig, ax = _canvas(16, 6.2)
    ax.text(0.2, 5.6, "(a) Cơ sở mẫu điều kiện của Bơ", weight="bold", size=10.5)
    for i, (path, n) in enumerate(sorted(base, key=lambda p: -len(p[0]))):
        _box(ax, 0.2, 4.3 - i * 0.9, 4.6, 0.65, f"{{{', '.join(path)}}} : {n}", size=10)
    ax.text(5.6, 5.6, "(b) Đếm lại trong cơ sở mẫu", weight="bold", size=10.5)
    for i, (item, n) in enumerate(sorted(cond.items(), key=lambda kv: -kv[1])):
        keep = n >= 2
        _box(ax, 5.6, 4.3 - i * 0.9, 4.0, 0.65,
             f"{item} : {n}" + ("" if keep else "  (loại, < 2)"),
             fc="white" if keep else NEUTRAL, color=INK if keep else MUTED, size=10)
    ax.text(10.6, 5.6, "(c) Cây FP điều kiện", weight="bold", size=10.5)
    _box(ax, 12.0, 4.3, 1.4, 0.6, "null", fc=NEUTRAL, ec=AXIS)
    ax.plot([12.7, 12.7], [4.3, 3.6], color=INK2, lw=1.0)
    _box(ax, 11.85, 3.0, 1.7, 0.6, f"{BM}:{cond[BM]}", fc=BLUE_100, ec=BLUE, size=10)
    _box(ax, 0.2, 0.3, 15.6, 1.3,
         "Tập phổ biến sinh ra từ nhánh Bơ: {Bơ} : 2 và {Bánh mì, Bơ} : 2.\n"
         "Sữa chỉ đạt 1 < $\\sigma_{min}$ = 2 trong cơ sở mẫu nên không tạo tập {Sữa, Bơ}.",
         fc=NEUTRAL, ec=GRID, size=10.5)
    return _save(fig, "conditional_tree", out_dir)


def fig_eclat_tidsets(out_dir: Path) -> Path:
    tids = {item: [i + 1 for i, t in enumerate(TOY_TRANSACTIONS) if item in t] for item in ITEM_ORDER}
    fig, ax = _canvas(16, 6.6)
    ax.text(0.2, 6.1, "Biểu diễn dọc: mỗi mục ứng với tập mã giao dịch (tidset)", weight="bold", size=10.5)
    cell = 0.62
    for j in range(6):
        ax.text(3.2 + j * cell + cell / 2, 5.45, f"T{j + 1}", ha="center", size=9.5, color=INK2)
    rows = [(item, tids[item]) for item in ITEM_ORDER]
    inter = sorted(set(tids[S]) & set(tids[BM]))
    rows.append(("Sữa ∩ Bánh mì", inter))
    for r, (name, ids) in enumerate(rows):
        y = 4.6 - r * 0.8 - (0.35 if r == len(rows) - 1 else 0)
        ax.text(0.2, y + cell / 2, name, va="center", size=10, weight="bold" if r == len(rows) - 1 else "normal")
        for j in range(6):
            on = (j + 1) in ids
            fc = (ORANGE_100 if r == len(rows) - 1 else BLUE_100) if on else "white"
            ec = (ORANGE if r == len(rows) - 1 else BLUE) if on else AXIS
            ax.add_patch(plt.Rectangle((3.2 + j * cell, y), cell - 0.06, cell, fc=fc, ec=ec, lw=0.8))
            if on:
                ax.text(3.2 + j * cell + cell / 2 - 0.03, y + cell / 2, "1", ha="center", va="center", size=9.5)
        ax.text(7.2, y + cell / 2, "{" + ", ".join(str(i) for i in ids) + f"}}   σ = {len(ids)}",
                va="center", size=10)
    _box(ax, 10.6, 1.4, 5.2, 2.2, "tid(Sữa ∪ Bánh mì)\n= tid(Sữa) ∩ tid(Bánh mì)\n= {1, 2, 5}  ⇒  σ = 3\n"
         "không cần quét lại CSDL", fc=NEUTRAL, ec=GRID, size=10.5)
    return _save(fig, "eclat_tidsets", out_dir)


def fig_ranking_metrics(out_dir: Path) -> Path:
    recs, targets = ["c", "a", "d", "e", "b"], {"a", "b"}
    m = ranking_metrics(recs, targets, 5)
    fig, ax = _canvas(16, 6.6)
    ax.text(0.2, 6.1, "Danh sách gợi ý Rec₅ (H = {a, b})", weight="bold", size=10.5)
    for r, item in enumerate(recs):
        hit = m["hits"][r] == 1
        x = 0.3 + r * 2.6
        _box(ax, x, 4.5, 2.0, 1.0, item, fc=BLUE_100 if hit else "white", ec=BLUE if hit else AXIS,
             size=13, weight="bold" if hit else "normal")
        ax.text(x + 1.0, 4.15, f"vị trí {r + 1}", ha="center", size=9.5, color=INK2)
        gain = f"1/log₂({r + 2}) = {vn(1 / math.log2(r + 2))}" if hit else "0"
        ax.text(x + 1.0, 3.6, gain, ha="center", size=9.5, color=INK if hit else MUTED)
    lines = [f"Precision@5 = 2/5 = {vn(m['precision'], 1)}", f"Recall@5 = 2/2 = {vn(m['recall'], 1)}",
             f"HitRate@5 = {m['hit']}",
             f"DCG@5 = {vn(1 / math.log2(3))} + {vn(1 / math.log2(6))} = {vn(m['dcg'])}",
             f"IDCG@5 = 1 + {vn(1 / math.log2(3))} = {vn(m['idcg'])}",
             f"NDCG@5 = {vn(m['dcg'])} / {vn(m['idcg'])} ≈ {vn(m['ndcg'])}"]
    _box(ax, 9.9, 0.2, 5.9, 3.0, "\n".join(lines), fc=NEUTRAL, ec=GRID, size=10.5)
    ax.text(0.3, 1.6, "Ô màu xanh: sản phẩm có trong tập mục tiêu H.\n"
                      "Lợi ích ở vị trí r là 1/log₂(r + 1) nếu trúng, 0 nếu trượt.", size=10, color=INK2)
    return _save(fig, "ranking_metrics_example", out_dir)


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Vẽ hình minh họa thuật toán")
    parser.add_argument("--out", type=Path, default=OUT_DIR)
    args = parser.parse_args(argv)
    _setup()
    rule = json.loads(SUMMARY.read_text(encoding="utf-8"))["figure_1_1_rule"]     # can chay notebook 01 truoc
    paths = [fig_basket_example(args.out, rule), fig_itemset_lattice(args.out), fig_apriori_steps(args.out),
             fig_fp_tree(args.out), fig_conditional_tree(args.out), fig_eclat_tidsets(args.out),
             fig_ranking_metrics(args.out)]
    for p in paths:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
