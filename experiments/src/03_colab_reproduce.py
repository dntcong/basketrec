# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#     text_representation:
#       extension: .py
#       format_name: percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # BasketRec – Notebook tái lập kết quả
#
# **Mở trên Google Colab.** Vào https://colab.research.google.com, chọn File > Upload notebook rồi chọn tệp này
# (`experiments/03_colab_reproduce.ipynb`). Nén thư mục `SourceCode` của gói nộp thành tệp `.zip` (chuột phải > Nén
# thành tệp ZIP), kéo tệp zip vào bảng Files (biểu tượng thư mục ở cột trái của Colab), rồi chọn Runtime > Run all.
#
# Notebook đi kèm khóa luận *Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp – Phân tích giỏ hàng*
# (Phạm Tấn Cường, Đặng Nguyễn Thành Công; GVHD TS. Lê Thị Vĩnh Thanh). Notebook chạy được trên Google Colab
# (Runtime > Run all) và trên máy cá nhân (mở trong thư mục `experiments` của repo). Không cần GPU.
#
# | Phần | Nội dung | Cần dữ liệu gốc | Thời gian |
# |---|---|---|---|
# | A | Tính lại Bảng 4.10, Bảng 4.11 và thống kê tập mục tiêu từ kết quả từng truy vấn của lần chạy đầy đủ | Không | khoảng 1 phút |
# | B | Suy luận bằng kho luật đã khai phá trên các giỏ hàng của Bảng 4.20, so gợi ý với sản phẩm khách thực sự mua | Không | vài giây |
# | C | Chạy lại toàn bộ quy trình: nạp dữ liệu, tiền xử lý, khai phá, đánh giá (chế độ quick; tùy chọn full) | Có, 680 MB | quick: vài phút; full: 30–60 phút |
#
# "Lần chạy đầy đủ" là notebook `01_basketrec_experiments.ipynb` chạy ở chế độ full, giữ nguyên output trong repo.
# Kho luật đã khai phá (mô hình) là tệp `web/data/basketrec.db`, có sẵn trong repo.

# %% [markdown]
# ## 0. Thiết lập

# %%
# Tren Colab: giai nen thu muc SourceCode (tep zip da tai len) hoac tai repo, cai thu vien dung phien ban;
# tren may: dung repo hien tai
import importlib.metadata
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_URL = "https://github.com/BeatBlue/shopping_cart-analysis.git"
IN_COLAB = "google.colab" in sys.modules
# Goi chi can cho Jupyter cuc bo va do tai E9; Colab da co san moi truong chay notebook
SKIP_PACKAGES = {"jupyter", "notebook", "nbconvert", "nbclient", "ipykernel", "locust", "requests"}


def run(cmd, **kwargs):
    print("$", " ".join(Path(c).name if isinstance(c, Path) else c for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kwargs)


if IN_COLAB:
    REPO = Path("/content/shopping_cart-analysis")
    upload = next(iter(sorted(Path("/content").glob("*.zip"))), None)
    if not REPO.exists() and upload:
        # Zip co the chua thu muc SourceCode hoac chi chua noi dung cua no
        unpacked = Path("/content/upload")
        shutil.unpack_archive(upload, unpacked)
        next(unpacked.rglob("experiments/config.yaml")).parents[1].rename(REPO)
    if not REPO.exists():
        try:
            run(["git", "clone", "--depth", "1", REPO_URL, REPO],
                env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"})
        except subprocess.CalledProcessError:
            raise RuntimeError("Không tải được repo. Nén thư mục SourceCode của gói nộp thành tệp .zip, "
                               "kéo vào bảng Files của Colab rồi chạy lại ô này.") from None
else:
    REPO = Path.cwd().resolve().parent if Path.cwd().name == "experiments" else Path.cwd().resolve()
EXP = REPO / "experiments"
assert (EXP / "config.yaml").exists(), f"Không tìm thấy repo tại {REPO}"

pins = [line.split("#")[0].strip() for line in (EXP / "requirements.txt").read_text(encoding="utf-8").splitlines()]
pins = [p for p in pins if p and p.split("==")[0] not in SKIP_PACKAGES]
mismatched = []
for pin in pins:
    name, version = pin.split("==")
    try:
        if importlib.metadata.version(name) != version:
            mismatched.append(pin)
    except importlib.metadata.PackageNotFoundError:
        mismatched.append(pin)
if mismatched and IN_COLAB:
    run([Path(sys.executable), "-m", "pip", "install", "-q", *mismatched])
    print(f"Đã cài {len(mismatched)} gói. Nếu Colab báo cần khởi động lại, chọn Runtime > Restart session rồi chạy lại từ ô này.")
else:
    print("Thư viện khác phiên bản đã ghim:", mismatched or "không có")
print("Repo:", REPO.name, "| Colab:", IN_COLAB)

# %%
# Thu vien dung chung va cau hinh thuc nghiem
import json
import math
import sqlite3
from collections import defaultdict

import numpy as np
import pandas as pd
import yaml
from IPython.display import Image, Markdown, display

CFG = yaml.safe_load((EXP / "config.yaml").read_text(encoding="utf-8"))
RESULTS = EXP / "results"
NOTEBOOK_SOURCE = (EXP / "src" / "01_basketrec_experiments.py").read_text(encoding="utf-8")
K_VALUES = CFG["recommend"]["k_values"]
SEL_K = int(CFG["recommend"]["selection_metric"].split("@")[1])
VOCAB_SIZE = CFG["vocab"]["size"]
pd.set_option("display.width", 160)


def notebook_code(start: str, end: str, namespace: dict) -> dict:
    """Chay dung doan ma cua notebook thuc nghiem (tu dong bat dau bang `start` den truoc `end`)."""
    i, j = NOTEBOOK_SOURCE.index(start), NOTEBOOK_SOURCE.index(end)
    exec(compile(NOTEBOOK_SOURCE[i:j], "01_basketrec_experiments.py", "exec"), namespace)
    return namespace


def show_report_table(name: str) -> None:
    """Hien bang Markdown da dung trong bao cao (bo dong chu thich va thuoc tinh)."""
    lines = (RESULTS / "tables" / f"{name}.md").read_text(encoding="utf-8").splitlines()
    caption = lines[0].removeprefix("Table: ").split(" {#")[0]
    display(Markdown(f"**{caption}**\n\n" + "\n".join(lines[1:])))


# %% [markdown]
# ## Phần A. Kiểm chứng các bảng kết quả chính
#
# Lần chạy đầy đủ lưu kết quả của từng truy vấn kiểm thử (18.270 truy vấn × 5 phương pháp) vào
# `results/per_query_test.parquet`. Các ô dưới tính lại Bảng 4.10 và Bảng 4.11 từ tệp này bằng chính mã của notebook
# thực nghiệm, rồi so với bảng đã dùng trong báo cáo (`e4_methods.csv`, `e4_bootstrap.csv`).

# %%
# Bang 4.10: Precision, Recall, HitRate, NDCG, Coverage tai K = 5, 10, 20
per_query = pd.read_parquet(RESULTS / "per_query_test.parquet")
methods = list(dict.fromkeys(per_query["method"]))
rows = []
for method in methods:
    q = per_query[per_query["method"] == method]
    for k in K_VALUES:
        rows.append({"method": method, "K": k, "precision": q[f"P@{k}"].mean(), "recall": q[f"R@{k}"].mean(),
                     "hitrate": q[f"HR@{k}"].mean(), "ndcg": q[f"NDCG@{k}"].mean(),
                     "coverage": len({y for items in q["items"] for y in items[:k]}) / VOCAB_SIZE})
table_4_10 = pd.DataFrame(rows)
saved = pd.read_csv(RESULTS / "e4_methods.csv")
check = table_4_10.merge(saved, on=["method", "K"], suffixes=("", "_saved"))
metrics = ["precision", "recall", "hitrate", "ndcg", "coverage"]
assert len(check) == len(saved) and all(np.allclose(check[m], check[f"{m}_saved"]) for m in metrics)
print(f"Tính lại từ {per_query['order_id'].nunique():,} truy vấn: khớp toàn bộ Bảng 4.10 (e4_methods.csv)")
table_4_10.pivot(index="method", columns="K", values=["precision", "hitrate", "ndcg"]).loc[methods].round(4)

# %%
# Bang 4.11: bootstrap ghep cap (cong thuc 4.4), cung seed va so lan lay mau lai nhu notebook thuc nghiem
ns = notebook_code("def paired_bootstrap", "\n# %% [markdown]\n# ### Kiểm chứng bộ gợi ý", {"np": np})
by_method = {m: per_query[per_query["method"] == m].reset_index(drop=True) for m in methods}
boot_rows = []
for model, base in [("Luật + lai", "Top-Popular"), ("Luật + lai", "Item-kNN"), ("Luật thuần", "Top-Popular")]:
    for short in ("P", "R", "HR", "NDCG"):
        column = f"{short}@{SEL_K}"
        a, b = by_method[model][column].to_numpy(), by_method[base][column].to_numpy()
        boot = ns["paired_bootstrap"](a, b, CFG["bootstrap"]["n_resamples"], CFG["bootstrap"]["ci"], CFG["seeds"]["split"])
        boot_rows.append({"model": model, "base": base, "metric": column, **boot,
                          "relative_change": (a.mean() - b.mean()) / b.mean()})
table_4_11 = pd.DataFrame(boot_rows)
saved_boot = pd.read_csv(RESULTS / "e4_bootstrap.csv")
for m in ["mean_diff", "low", "high", "relative_change"]:
    assert np.allclose(table_4_11[m], saved_boot[m]), m
print("Khớp toàn bộ Bảng 4.11 (e4_bootstrap.csv): khoảng tin cậy 95% của mọi khác biệt đều không chứa 0")
table_4_11.round(4)

# %% [markdown]
# **Ý nghĩa thực tế của các độ đo (mục 4.5.1).** Mỗi truy vấn chỉ che 20% giỏ hàng, nên tập mục tiêu $H$ rất nhỏ
# và Precision@10 bị chặn trên bởi $\min(|H|, 10)/10$ (công thức 4.3). Ô dưới tính các con số được trích trong báo cáo.

# %%
h = by_method["Luật + lai"]["n_targets"]
ceiling = (np.minimum(h, 10) / 10).mean()
p10 = by_method["Luật + lai"][f"P@{SEL_K}"].mean()
hr10 = by_method["Luật + lai"][f"HR@{SEL_K}"].mean()
print(f"|H| trung bình: {h.mean():.2f}; truy vấn chỉ che 1 sản phẩm: {(h == 1).mean():.1%}; che không quá 2: {(h <= 2).mean():.1%}")
print(f"Trần Precision@10 trung bình: {ceiling:.3f}; Luật + lai đạt {p10:.4f}, bằng {p10 / ceiling:.0%} mức trần")
print(f"HitRate@10 = {hr10:.4f}: cứ khoảng {1 / hr10:.1f} giỏ thì có một giỏ mà 10 gợi ý chứa đúng sản phẩm khách đã mua")
display(Image(filename=str(EXP / "figures" / "fig4_11_method_comparison.png"), width=760))

# %% [markdown]
# Các bảng chính khác của Chương 4 lấy trực tiếp từ kết quả của lần chạy đầy đủ:

# %%
for name in ["e1_mining", "selection", "e5_scoring", "e7_stability"]:
    show_report_table(name)

# %% [markdown]
# ## Phần B. Suy luận bằng kho luật đã khai phá
#
# Kho luật `web/data/basketrec.db` chứa 15.362 luật của cấu hình được chọn (FP-Growth, min_support 0,0005,
# min_confidence 0,01) cùng danh sách sản phẩm phổ biến. Ô dưới nạp kho luật và dựng bộ gợi ý Luật + lai bằng đúng mã
# `RuleRecommender` của notebook thực nghiệm (cũng là mã mà dịch vụ web được kiểm thử đối chiếu).

# %%
with sqlite3.connect(f"file:{REPO / 'web' / 'data' / 'basketrec.db'}?mode=ro", uri=True) as con:
    config_id, scoring, n_transactions = con.execute(
        "SELECT config_id, scoring, n_transactions FROM mining_configs WHERE is_default = 1").fetchone()
    rules = pd.read_sql_query("SELECT antecedent_key, consequent_key, support_count, support, confidence, lift "
                              "FROM rules WHERE config_id = ?", con, params=(config_id,))
    popular = [(pid, count / n_transactions) for pid, count in con.execute(
        "SELECT product_id, count FROM popular_items WHERE config_id = ? ORDER BY rank", (config_id,))]
    products = pd.read_sql_query("SELECT product_id, product_name FROM products", con)
rules["antecedent"] = [tuple(int(p) for p in key.split(",")) for key in rules["antecedent_key"]]
rules["consequent"] = rules["consequent_key"].astype(int)
RuleRecommender = notebook_code("SCORING_MODE = ", "class TopPopular",
                                {"math": math, "pd": pd, "defaultdict": defaultdict})["RuleRecommender"]
recommender = RuleRecommender(rules, popular, scoring, fill=True)
NAME = dict(zip(products["product_id"], products["product_name"]))
PRODUCT_ID = {name: pid for pid, name in NAME.items()}
print(f"Cấu hình {config_id}: {len(rules):,} luật, hàm điểm {scoring}, {len(popular):,} sản phẩm phổ biến")


def evidence_rule(basket: set, y: int) -> str:
    """Luat giai thich cho goi y y: luat co ve trai nam trong gio, confidence cao nhat."""
    hits = rules[(rules["consequent"] == y) & rules["antecedent"].map(lambda x: set(x) <= basket)]
    r = hits.sort_values(["confidence", "support_count"], ascending=False).iloc[0]
    left = " + ".join(NAME[p] for p in r["antecedent"])
    return f"{left} → {NAME[y]} (support {r['support']:.4f}, confidence {r['confidence']:.3f}, lift {r['lift']:.2f})"


def recommend_names(basket_names: list, targets: set = frozenset(), top_n: int = 10) -> pd.DataFrame:
    basket = {PRODUCT_ID[n] for n in basket_names}
    rows = []
    for rank, (y, score, source) in enumerate(recommender.recommend(tuple(sorted(basket)), top_n), start=1):
        rows.append({"Hạng": rank, "Gợi ý": NAME[y], "Nguồn": "Luật" if source == "rule" else "Phổ biến",
                     "Điểm": round(score, 4), "Trúng": "Có" if y in targets else "",
                     "Luật giải thích": evidence_rule(basket, y) if source == "rule" else ""})
    return pd.DataFrame(rows)


# %% [markdown]
# **Tái hiện Bảng 4.20.** Mỗi dòng của Bảng 4.20 gồm giỏ quan sát $B$, sản phẩm bị che $H$ (nhãn thật) và 5 gợi ý đầu.
# Ô dưới chạy lại bộ gợi ý trên đúng các giỏ đó và kiểm tra 5 gợi ý đầu cùng nguồn (luật hay phổ biến) trùng với bảng.

# %%
example_lines = (RESULTS / "tables" / "e8_examples.md").read_text(encoding="utf-8").splitlines()[3:]
for line in example_lines:
    case, basket_text, target_text, top5_text, outcome = [c.strip() for c in line.strip("|").split("|")]
    basket_names = basket_text.split("; ")
    targets = {PRODUCT_ID[n.replace("**", "")] for n in target_text.split("; ")}
    expected = [(n.replace("**", "").rstrip("†"), "Luật" if n.endswith("†") else "Phổ biến") for n in top5_text.split("; ")]
    result = recommend_names(basket_names, targets)
    assert list(zip(result["Gợi ý"][:5], result["Nguồn"][:5])) == expected, case
    display(Markdown(f"**{case}** – giỏ: {basket_text}; sản phẩm thật bị che: {target_text}. Bảng 4.20: {outcome}"))
    display(result.head(5))
print("5 gợi ý đầu và nguồn của cả", len(example_lines), "ví dụ trùng với Bảng 4.20")

# %% [markdown]
# **Thử giỏ hàng tùy ý.** Sửa danh sách tên sản phẩm (đúng tên trong danh mục Instacart) rồi chạy lại ô.

# %%
recommend_names(["Organic Fuji Apple"])

# %% [markdown]
# ## Phần C. Chạy lại toàn bộ quy trình
#
# Phần này cần sáu tệp CSV của Instacart (680 MB) rồi chạy notebook `01_basketrec_experiments` theo thứ tự nạp dữ
# liệu, tiền xử lý, chia tập, khai phá, đánh giá. Khi chạy từ repo đã clone, dữ liệu được tải bằng Git LFS; khi chạy từ
# thư mục `SourceCode` của gói nộp, tải sáu tệp theo `Data/LinkData.txt` và đặt vào thư mục `Data/`. Chưa có dữ liệu
# thì phần này được bỏ qua, Phần A và B không bị ảnh hưởng.
#
# - `RUN_QUICK = True`: chế độ quick, mẫu 20.000 đơn và lưới rút gọn, kiểm tra toàn bộ quy trình trong vài phút. Kết quả
#   ghi vào `results/quick`, notebook đã chạy là `01_basketrec_experiments.quick.ipynb`. Số liệu khác báo cáo vì mẫu nhỏ hơn.
# - `RUN_FULL = True`: chế độ full như báo cáo (khoảng 30 phút trên máy thực nghiệm, lâu hơn trên Colab), ghi đè `results/` và
#   `01_basketrec_experiments.ipynb`; sau đó chạy lại Phần A, B để kiểm chứng. Chất lượng gợi ý cho đúng số liệu
#   của báo cáo vì seed cố định; thời gian và bộ nhớ của E1, E2 dao động theo máy.
#
# Nguồn dữ liệu dự phòng: bộ *Instacart Market Basket Analysis* trên Kaggle (cùng sáu tệp CSV), giải nén vào thư mục `Data/`.

# %%
RUN_QUICK = True
RUN_FULL = False


def ensure_data() -> bool:
    """Tai Data/*.csv bang Git LFS neu trong repo moi chi co tep con tro; tra ve False neu chua co du lieu."""
    csvs = sorted((REPO / "Data").glob("*.csv"))
    pointers = [p for p in csvs if p.open("rb").read(40).startswith(b"version https://git-lfs")]
    if len(csvs) == 6 and not pointers:
        print("Dữ liệu đã có:", ", ".join(f"{p.name} ({p.stat().st_size / 2**20:.1f} MB)" for p in csvs))
        return True
    if not (REPO / ".git").exists():
        print("Chưa có dữ liệu, bỏ qua Phần C. Tải sáu tệp CSV theo Data/LinkData.txt, đặt vào thư mục Data/ rồi chạy lại ô này.")
        return False
    if subprocess.run(["git", "lfs", "version"], capture_output=True).returncode != 0:
        run(["apt-get", "-qq", "install", "-y", "git-lfs"])
    run(["git", "lfs", "install", "--local"], cwd=REPO)
    run(["git", "lfs", "pull", "--include", "Data/*.csv"], cwd=REPO)
    return True


def run_experiments(profile: str) -> Path:
    """Chuyen ma nguon notebook sang .ipynb va chay het, giong experiments/build_notebooks.ps1."""
    out = EXP / ("01_basketrec_experiments.ipynb" if profile == "full" else f"01_basketrec_experiments.{profile}.ipynb")
    run([Path(sys.executable), "-m", "jupytext", "--to", "ipynb", "--output", out, EXP / "src" / "01_basketrec_experiments.py"])
    run([Path(sys.executable), "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
         "--ExecutePreprocessor.timeout=-1", out], cwd=EXP, env={**os.environ, "BASKETREC_PROFILE": profile})
    return out


DATA_READY = (RUN_QUICK or RUN_FULL) and ensure_data()
for profile, wanted in (("quick", RUN_QUICK), ("full", RUN_FULL)):
    if wanted and DATA_READY:
        print("Đã chạy xong:", run_experiments(profile).name)

# %%
# Ket qua chinh cua lan chay quick: E4 tai K chon tham so va kich thuoc mau
if RUN_QUICK and DATA_READY:
    quick = json.loads((RESULTS / "quick" / "summary.json").read_text(encoding="utf-8"))
    e4_quick = pd.read_csv(RESULTS / "quick" / "e4_methods.csv")
    print(f"Chế độ quick: {quick['data']['n_dev']} đơn khai phá, {quick['e4']['n_test_queries']} truy vấn kiểm thử, "
          f"{quick['e4']['n_rules']} luật")
    display(e4_quick[e4_quick["K"] == SEL_K].set_index("method")[metrics].round(4))
