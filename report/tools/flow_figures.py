# Ve cac hinh quy trinh, kien truc dang ngang bang matplotlib (kiem soat bo cuc chinh xac).
# Cach dung: python -m report.tools.flow_figures [--out report/assets/diagrams]
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

from report.tools.concept_figures import (
    AXIS, BLUE, BLUE_100, GRID, INK, INK2, MUTED, NEUTRAL, ORANGE, ORANGE_100, ROOT,
    _arrow, _box, _canvas, _save, _setup,
)

OUT_DIR = ROOT / "report" / "assets" / "diagrams"
AQUA, AQUA_100 = "#1baf7a", "#d4f2e6"


def _panel(ax, x, y, w, h, title):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="#fcfcfb", ec=AXIS, lw=0.9, zorder=0))
    ax.text(x + 0.2, y + h - 0.35, title, weight="bold", size=10.5, va="center", zorder=3)


def problem_io(out: Path) -> Path:
    fig, ax = _canvas(16, 7.4)
    ax.text(0.3, 6.95, "Đầu vào", weight="bold", size=11)
    _box(ax, 0.3, 4.7, 4.2, 1.6, "Giỏ hàng hiện tại\nB ⊆ I (có thể rỗng)")
    _box(ax, 0.3, 2.7, 4.2, 1.2, "Số lượng gợi ý N")
    _box(ax, 5.3, 2.3, 5.4, 4.0, "BasketRec\n\nTìm luật X → y với X ⊆ B\nTính score(y | B)\n"
                                 "Lấp đầy bằng Top-Popular", fc=BLUE_100, ec=BLUE)
    _box(ax, 5.3, 0.4, 5.4, 1.2, "Kho luật ℛ khai phá ngoại tuyến từ D", fc=NEUTRAL, ec=GRID)
    ax.text(11.5, 6.95, "Đầu ra", weight="bold", size=11)
    _box(ax, 11.5, 2.3, 4.2, 4.0, "Danh sách N sản phẩm\ny ∉ B, giảm dần theo\nscore(y | B)\n\n"
                                  "Mỗi phần tử: điểm,\nnguồn (luật/phổ biến),\nluật giải thích")
    _box(ax, 11.5, 0.4, 4.2, 1.2, "Ràng buộc: p95 < 100 ms", fc=NEUTRAL, ec=GRID)
    _arrow(ax, 4.55, 5.5, 5.25, 4.9)
    _arrow(ax, 4.55, 3.3, 5.25, 3.7)
    _arrow(ax, 10.75, 4.3, 11.45, 4.3)
    _arrow(ax, 8.0, 1.65, 8.0, 2.25)
    return _save(plt.gcf(), "problem_io", out)


def research_process(out: Path) -> Path:
    fig, ax = _canvas(16, 6.8)
    steps = [
        ("Tổng quan tài liệu\n(luật kết hợp,\nhệ khuyến nghị)", "theory"),
        ("Thu thập,\ntiền xử lý dữ liệu\nInstacart", "exp"),
        ("Khai phá\ntập phổ biến,\nsinh luật kết hợp", "exp"),
        ("Xếp hạng gợi ý\n(hàm điểm,\ncơ chế lai)", "exp"),
        ("Đánh giá ngoại tuyến\n(validation, test,\nbootstrap)", "exp"),
        ("Xây dựng API,\ngiao diện (Node.js,\nReact, Docker)", "soft"),
        ("Đánh giá\ntrực tuyến\n(độ trễ p50, p95)", "soft"),
        ("Kết luận,\nhướng phát triển", "theory"),
    ]
    style = {"theory": (NEUTRAL, AXIS), "exp": (BLUE_100, BLUE), "soft": (ORANGE_100, ORANGE)}
    xs = [0.25, 4.3, 8.35, 12.4]
    w, h = 3.55, 1.5
    pos = [(xs[i], 4.4) for i in range(4)] + [(xs[3 - i], 1.9) for i in range(4)]
    for i, ((text, kind), (x, y)) in enumerate(zip(steps, pos)):
        fc, ec = style[kind]
        _box(ax, x, y, w, h, f"{i + 1}. {text}", fc=fc, ec=ec, size=9.5)
    for i in range(3):
        _arrow(ax, xs[i] + w + 0.05, 5.15, xs[i + 1] - 0.05, 5.15)
        _arrow(ax, xs[3 - i] - 0.05, 2.65, xs[2 - i] + w + 0.05, 2.65)
    _arrow(ax, xs[3] + w / 2, 4.35, xs[3] + w / 2, 3.45)
    legend = [(NEUTRAL, AXIS, "Nghiên cứu lý thuyết, tổng kết"), (BLUE_100, BLUE, "Nghiên cứu thực nghiệm"),
              (ORANGE_100, ORANGE, "Phát triển phần mềm")]
    for x0, (fc, ec, text) in zip([0.3, 5.6, 10.2], legend):
        ax.add_patch(plt.Rectangle((x0, 0.55), 0.6, 0.4, fc=fc, ec=ec))
        ax.text(x0 + 0.8, 0.75, text, va="center", size=10, color=INK2)
    return _save(plt.gcf(), "research_process", out)


def kdd_process(out: Path) -> Path:
    fig, ax = _canvas(16, 7.6)
    stores = ["Dữ liệu", "Dữ liệu\nmục tiêu", "Dữ liệu\nđã làm sạch", "Dữ liệu\nđã biến đổi", "Mẫu", "Tri thức"]
    steps = ["Chọn lọc", "Tiền xử lý", "Biến đổi", "Khai phá\ndữ liệu", "Diễn giải,\nđánh giá"]
    w, h, dx, dy = 1.95, 1.0, 2.75, 1.0
    for i, name in enumerate(stores):
        x, y = 0.2 + i * dx, 0.4 + i * dy
        final = i == len(stores) - 1
        _box(ax, x, y, w, h, name, fc=BLUE_100 if final else "white", ec=BLUE, size=10.5)
        if i < len(steps):
            # Mui ten gap khuc: len tu dinh hop hien tai roi sang canh trai hop ke tiep
            x_mid, y_next = x + w / 2, y + dy + h / 2
            ax.plot([x_mid, x_mid], [y + h + 0.02, y_next], color=INK2, lw=1.1, zorder=1)
            _arrow(ax, x_mid, y_next, x + dx - 0.04, y_next)
            mining = steps[i].startswith("Khai phá")
            ax.text(x_mid + 0.12, y_next + 0.12, steps[i], ha="left", va="bottom", size=10,
                    color=ORANGE if mining else INK2, weight="bold" if mining else "normal")
    ax.text(0.2, 7.0, "Khóa luận tập trung vào bước khai phá: tìm tập mục phổ biến và luật kết hợp.",
            size=10, color=INK2)
    return _save(plt.gcf(), "kdd_process", out)


def two_stage_architecture(out: Path) -> Path:
    fig, ax = _canvas(16, 9.6)
    _panel(ax, 0.2, 0.3, 6.6, 9.0, "Giai đoạn ngoại tuyến (notebook Python)")
    offline = ["Dữ liệu Instacart (6 tệp CSV)", "Tiền xử lý, lấy mẫu,\nchia train/validation/test",
               "Khai phá tập phổ biến\n(Apriori, FP-Growth, ECLAT)", "Sinh luật X → y\n(confidence, lift > 1)",
               "Đánh giá ngoại tuyến E1–E8,\nchọn cấu hình phục vụ"]
    ys = [7.4, 5.95, 4.5, 3.05, 1.6]
    for text, y in zip(offline, ys):
        _box(ax, 0.6, y, 5.8, 1.05, text, size=10.5)
    for a, b in zip(ys, ys[1:]):
        _arrow(ax, 3.5, a - 0.03, 3.5, b + 1.08)
    _box(ax, 7.15, 3.55, 2.3, 1.7, "Kho luật\nSQLite\n(basketrec.db)", fc=BLUE_100, ec=BLUE, size=10.5)
    _arrow(ax, 6.45, 3.55, 7.1, 4.0)
    _arrow(ax, 6.45, 2.1, 7.1, 3.75)
    ax.text(7.25, 2.75, "luật và cấu hình\nđã chọn", size=9, color=INK2, ha="left", va="center")
    _panel(ax, 9.8, 0.3, 6.0, 9.0, "Giai đoạn trực tuyến (Express)")
    online = ["Nạp cấu hình đang phục vụ\nthành chỉ mục ngược (RuleIndex)",
              "API /api/v1/recommend:\nlọc X ⊆ B, tính điểm, lấp đầy",
              "Giao diện React: giỏ hàng,\nkhung \"Thường được mua cùng\""]
    oys = [6.2, 4.15, 2.1]
    for text, y in zip(online, oys):
        _box(ax, 10.2, y, 5.2, 1.25, text, size=10.5)
    _arrow(ax, 9.5, 4.6, 10.15, 6.7)
    _arrow(ax, 12.8, 6.17, 12.8, 5.43)
    _arrow(ax, 12.2, 3.37, 12.2, 4.12)
    _arrow(ax, 13.4, 4.12, 13.4, 3.37)
    ax.text(12.1, 3.75, "giỏ B", ha="right", va="center", size=9.5, color=INK2)
    ax.text(13.5, 3.75, "Top-N kèm\ngiải thích", ha="left", va="center", size=9.5, color=INK2)
    _box(ax, 11.3, 0.6, 3.0, 0.8, "Người dùng", fc=NEUTRAL, ec=AXIS, size=10.5)
    _arrow(ax, 12.8, 1.42, 12.8, 2.05, style="<|-|>")
    return _save(plt.gcf(), "two_stage_architecture", out)


def data_split(out: Path) -> Path:
    fig, ax = _canvas(16, 7.9)
    ax.text(0.5, 7.45, "Mẫu 100.000 order_id từ order_products__prior, chia theo order_id (seed 42)",
            size=10.5, weight="bold")
    x0, total_w, y, h = 0.5, 15.0, 5.6, 0.85
    parts = [("Train: 70.000 đơn", 0.7, BLUE), ("10.000", 0.1, AQUA), ("Test: 20.000 đơn", 0.2, ORANGE)]
    x = x0
    for label, frac, fc in parts:
        w = total_w * frac
        ax.add_patch(plt.Rectangle((x, y), w - 0.06, h, fc=fc, ec="white", lw=0))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", size=10, color="white", weight="bold")
        x += w
    ax.text(x0 + total_w * 0.75, y + h + 0.12, "Validation", ha="center", va="bottom", size=10,
            color=AQUA, weight="bold")
    train_end = x0 + total_w * 0.7
    val_end = x0 + total_w * 0.8
    # Giai doan chon tham so
    ax.plot([x0, train_end - 0.06], [5.25, 5.25], color=BLUE, lw=2)
    ax.plot([train_end, val_end - 0.06], [5.25, 5.25], color=AQUA, lw=2)
    ax.text(x0, 4.85, "Chọn tham số: khai phá, vocabulary, Top-Popular trên Train → đánh giá trên Validation",
            size=10, color=INK2, va="center")
    ax.plot([x0, val_end - 0.06], [4.35, 4.35], color=BLUE, lw=2)
    ax.plot([val_end, x0 + total_w], [4.35, 4.35], color=ORANGE, lw=2)
    ax.text(x0, 3.95, "Mô hình cuối: khai phá lại trên Train ∪ Validation (80.000 đơn) → đánh giá một lần trên Test",
            size=10, color=INK2, va="center")
    ax.text(0.5, 3.1, "Tách mỗi đơn đánh giá (seed 43): T′ = T ∩ V, |H| = max(1, ⌊0,2·|T′|⌋), B = T′ \\ H",
            size=10.5, weight="bold")
    cell = 1.0
    for i in range(10):
        is_target = i >= 8
        ax.add_patch(plt.Rectangle((0.5 + i * cell, 1.5), cell - 0.08, 0.8,
                                   fc=ORANGE_100 if is_target else BLUE_100,
                                   ec=ORANGE if is_target else BLUE, lw=0.9))
        ax.text(0.5 + i * cell + 0.46, 1.9, f"y{i + 1}", ha="center", va="center", size=10)
    ax.text(4.4, 1.1, "giỏ quan sát B (gửi vào hệ thống)", ha="center", size=10, color=BLUE)
    ax.text(9.4, 1.1, "tập mục tiêu H (đáp án)", ha="center", size=10, color=ORANGE)
    ax.text(10.9, 1.9, "ví dụ |T′| = 10 ⇒ |H| = 2", size=10, color=INK2, va="center")
    ax.text(0.5, 0.45, "Sản phẩm ngoài V (OOV) không thuộc T′ và được thống kê riêng.", size=10, color=MUTED)
    return _save(plt.gcf(), "data_split", out)


def inverted_index(out: Path) -> Path:
    fig, ax = _canvas(16, 7.0)
    ax.text(0.3, 6.55, "Tập luật ℛ", weight="bold", size=10.5)
    rules = [("r1", "{A} → C"), ("r2", "{A, B} → D"), ("r3", "{B} → C"), ("r4", "{E} → A"), ("r5", "{B, E} → F")]
    for i, (rid, text) in enumerate(rules):
        _box(ax, 0.3, 5.5 - i * 0.85, 3.6, 0.65, f"{rid}:  {text}", size=10.5)
    ax.text(5.0, 6.55, r"Chỉ mục ngược: sản phẩm b → $\mathcal{R}_b$", weight="bold", size=10.5)
    index = [("A", ["r1", "r2"]), ("B", ["r2", "r3", "r5"]), ("E", ["r4", "r5"])]
    for i, (item, ids) in enumerate(index):
        y = 5.4 - i * 1.15
        _box(ax, 5.0, y, 1.0, 0.75, item, fc=BLUE_100, ec=BLUE, size=11, weight="bold")
        for j, rid in enumerate(ids):
            _box(ax, 6.5 + j * 1.25, y + 0.05, 1.05, 0.65, rid, size=10.5)
            if j == 0:
                _arrow(ax, 6.05, y + 0.37, 6.45, y + 0.37)
    _box(ax, 10.2, 2.1, 5.7, 4.1,
         "Truy vấn B = {A, B}\n\n" + r"C(B) = $\mathcal{R}_A \cup \mathcal{R}_B$ = {r1, r2, r3, r5}" + "\n\n"
         "Kiểm tra X ⊆ B:\nr1, r2, r3 thỏa; r5 không thỏa\nvì {B, E} ⊄ B\n\n"
         + r"$\mathcal{R}(B)$ = {r1, r2, r3} → ứng viên C, D", fc=NEUTRAL, ec=GRID, size=10)
    ax.text(0.3, 0.9, "A–F là mã sản phẩm. Chỉ mục được dựng một lần khi dịch vụ khởi động; mỗi truy vấn chỉ duyệt\n"
                      "danh sách luật của các sản phẩm có trong giỏ thay vì toàn bộ ℛ.", size=10, color=INK2)
    return _save(plt.gcf(), "inverted_index", out)


def hybrid_fill(out: Path) -> Path:
    fig, ax = _canvas(16, 5.4)
    n_rule, n_total, cell = 4, 10, 1.5
    for i in range(n_total):
        from_rule = i < n_rule
        x = 0.4 + i * cell
        ax.add_patch(plt.Rectangle((x, 2.7), cell - 0.1, 1.0, fc=BLUE_100 if from_rule else ORANGE_100,
                                   ec=BLUE if from_rule else ORANGE, lw=0.9))
        ax.text(x + (cell - 0.1) / 2, 3.2, f"y{i + 1}" if from_rule else f"p{i + 1 - n_rule}", ha="center",
                va="center", size=11)
        ax.text(x + (cell - 0.1) / 2, 2.35, str(i + 1), ha="center", size=9.5, color=MUTED)
    ax.plot([0.4, 0.4 + n_rule * cell - 0.1], [4.0, 4.0], color=BLUE, lw=2)
    ax.text(0.4 + n_rule * cell / 2, 4.35, "Từ luật: " + r"$n_r$" + " = 4 sản phẩm điểm cao nhất\n"
                                          "(source = \"rule\")", ha="center", size=10, color=BLUE)
    ax.plot([0.4 + n_rule * cell, 0.4 + n_total * cell - 0.1], [4.0, 4.0], color=ORANGE, lw=2)
    ax.text(0.4 + (n_rule + n_total) * cell / 2, 4.35,
            "Lấp đầy: " + r"$N - n_r$" + " = 6 sản phẩm phổ biến nhất trên " + r"$V \setminus B'$" + "\n"
            "(source = \"popular\")", ha="center", size=10, color=ORANGE)
    ax.text(0.4, 1.45, "B′ = B ∪ (các sản phẩm đã được luật đề xuất), nên danh sách không lặp sản phẩm.\n"
                       "Nếu không có luật nào được kích hoạt (" + r"$n_r$" + " = 0) thì cả danh sách lấy từ "
                       "Top-Popular và fallback_used = true.", size=10, color=INK2, va="top")
    return _save(plt.gcf(), "hybrid_fill", out)


FIGURES = {f.__name__: f for f in [problem_io, research_process, kdd_process, two_stage_architecture,
                                     data_split, inverted_index, hybrid_fill]}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Vẽ hình quy trình và kiến trúc")
    parser.add_argument("--out", type=Path, default=OUT_DIR)
    args = parser.parse_args(argv)
    _setup()
    for draw in FIGURES.values():
        print(draw(args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
