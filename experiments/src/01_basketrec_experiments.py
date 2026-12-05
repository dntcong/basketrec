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
# # Thực nghiệm BasketRec – Chương 4
#
# Notebook này chạy toàn bộ thực nghiệm của Chương 4 khóa luận *Xây dựng hệ thống khuyến nghị sản phẩm
# bằng luật kết hợp – Phân tích giỏ hàng*: phân tích dữ liệu, ba thuật toán khai phá (Apriori, FP-Growth,
# ECLAT), các thí nghiệm E1–E8 và xuất kho luật cho hệ thống web. Mọi tham số nằm trong `config.yaml`;
# chạy lại từ đầu đến cuối sẽ sinh lại đúng các bảng, hình trong báo cáo.
#
# Chế độ chạy: biến môi trường `BASKETREC_PROFILE=quick` chạy nhanh trên mẫu nhỏ để kiểm tra quy trình;
# mặc định là `full`.

# %% [markdown]
# ## 0. Thiết lập

# %%
# Thu vien, cau hinh, duong dan
import gc
import json
import math
import os
import platform
import subprocess
import sys
import time
import tracemalloc
from collections import Counter, defaultdict
from importlib.metadata import version as pkg_version
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

import matplotlib
import numpy as np
import pandas as pd
import yaml
from mlxtend.frequent_patterns import fpgrowth as mlxtend_fpgrowth
from scipy import sparse

IN_NOTEBOOK = "ipykernel" in sys.modules
if not IN_NOTEBOOK:
    matplotlib.use("Agg")
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mac dinh cp1252
import matplotlib.pyplot as plt  # noqa: E402

EXP_DIR = Path(os.environ.get("BASKETREC_EXP_DIR", Path.cwd())).resolve()


def deep_merge(base: dict, override: dict) -> dict:
    """Gop hai cau hinh long nhau, gia tri trong override duoc uu tien."""
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def load_config(path: Path, profile: str | None = None) -> dict:
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    profile = profile or os.environ.get("BASKETREC_PROFILE") or cfg["run_profile"]
    if profile == "quick":
        # Ket qua che do quick ghi vao cac duong dan rieng (quick.paths), khong de len ket qua that
        cfg = deep_merge(cfg, cfg["quick"])
    cfg["profile"] = profile
    return cfg


CFG = load_config(EXP_DIR / "config.yaml")
PATHS = {key: (EXP_DIR / value).resolve() for key, value in CFG["paths"].items()}
for key in ("results_dir", "tables_dir", "figures_dir", "cache_dir"):
    PATHS[key].mkdir(parents=True, exist_ok=True)
SUMMARY: dict = {}
print("Chế độ chạy:", CFG["profile"], "| thư mục:", EXP_DIR)

# %%
# Tien ich: dinh dang so, ghi bang Markdown cho bao cao, luu ket qua, kieu bieu do


def fmt_vi(x, decimals: int = 2, percent: bool = False) -> str:
    """So kieu Viet Nam: dau phay thap phan, dau cham phan nghin."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    if percent:
        x = x * 100
    text = f"{x:,.{decimals}f}".replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "−")
    return text + ("%" if percent else "")


def fmt_en(x, decimals: int = 2, percent: bool = False) -> str:
    """So kieu tieng Anh cho phan Abstract."""
    if percent:
        x = x * 100
    return f"{x:,.{decimals}f}" + ("%" if percent else "")


def write_md_table(df: pd.DataFrame, name: str, caption: str, widths=None, font=None) -> Path:
    """Ghi bang Markdown co dong 'Table:' de trinh dung bao cao nhung truc tiep."""
    attrs = [f"#tbl:{name.replace('_', '-')}"]
    if widths:
        attrs.append("widths=" + ",".join(str(w) for w in widths))
    if font:
        attrs.append(f"font={font}")
    esc = lambda value: str(value).replace("|", "\\|")
    lines = [f"Table: {caption} {{{' '.join(attrs)}}}",
             "| " + " | ".join(esc(c) for c in df.columns) + " |",
             "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(esc(v) for v in row) + " |" for row in df.itertuples(index=False)]
    path = PATHS["tables_dir"] / f"{name}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def save_json(obj, name: str) -> None:
    (PATHS["results_dir"] / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1),
                                                     encoding="utf-8")


def save_csv(df: pd.DataFrame, name: str) -> None:
    df.to_csv(PATHS["results_dir"] / f"{name}.csv", index=False, encoding="utf-8")


def show(obj) -> None:
    if IN_NOTEBOOK:
        from IPython.display import display
        display(obj)
    else:
        print(obj)


# Bang mau va kieu bieu do theo ky nang dataviz (da kiem tra do tuong phan, mu mau tren nen trang)
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
BLUE_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#1c5cab", "#104281", "#0d366b"]
plt.rcParams.update({
    "font.family": ["Times New Roman", "Cambria Math", "DejaVu Serif"], "font.size": 11,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK, "axes.titlesize": 11, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 100, "savefig.dpi": 200,
})


def vi_formatter(decimals: int = 0, percent: bool = False):
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda value, _pos: fmt_vi(value, decimals, percent))


def tick_decimals(ticks) -> int:
    """So chu so thap phan vua du de buoc chia truc khong bi lam tron (tranh nhan trung nhau)."""
    steps = np.diff(np.sort(np.asarray(ticks, dtype=float)))
    step = steps[steps > 0].min() if (steps > 0).any() else 1.0
    return next(d for d in range(7) if abs(round(step, d) - step) <= step * 1e-6)


class ViTickFormatter(matplotlib.ticker.Formatter):
    """Nhan truc kieu Viet Nam; so chu so thap phan chon luc ve, theo cac moc chia thuc te."""

    def __init__(self, percent: bool = False):
        self.percent = percent

    def format_ticks(self, values):
        decimals = tick_decimals(np.asarray(values, dtype=float) * (100 if self.percent else 1))
        return [fmt_vi(v, decimals, self.percent) for v in values]

    def __call__(self, x, pos=None):
        return self.format_ticks([x])[0]


def save_fig(fig, name: str) -> Path:
    path = PATHS["figures_dir"] / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    if IN_NOTEBOOK:
        plt.show()
    plt.close(fig)
    return path


def disk_of(path: Path) -> str:
    """O dia chua thu muc thuc nghiem (ten, loai, chuan giao tiep), doc tu Windows; he dieu hanh khac ghi '–'."""
    if sys.platform != "win32":
        return "–"
    script = (f"$d = Get-Partition -DriveLetter {path.resolve().drive.rstrip(':')} | Get-Disk; "
              "$p = Get-PhysicalDisk | Where-Object DeviceId -eq $d.Number; "
              "\"$($d.FriendlyName) ($($p.MediaType), $($p.BusType))\"")
    result = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True)
    return result.stdout.strip() or "–"


def environment_info() -> dict:
    """Cau hinh phan cung, he dieu hanh va phien ban thu vien tai thoi diem chay."""
    import psutil
    cpu = platform.processor()
    if sys.platform == "win32":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    elif Path("/proc/cpuinfo").exists():
        cpu = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                   if line.startswith("model name"))
    packages = {"pandas": "pandas", "numpy": "numpy", "scipy": "scipy", "mlxtend": "mlxtend",
                "matplotlib": "matplotlib", "networkx": "networkx", "pyarrow": "pyarrow",
                "nbconvert": "nbconvert", "jupytext": "jupytext", "locust": "locust", "psutil": "psutil"}
    info = {
        "cpu": cpu, "physical_cores": psutil.cpu_count(logical=False), "logical_cores": psutil.cpu_count(),
        "ram_gb": round(psutil.virtual_memory().total / 2**30, 1), "disk": disk_of(EXP_DIR),
        "os": platform.platform(),
        "os_release": f"{platform.system()} {platform.release()} (build {platform.version()})",
        "python": platform.python_version(),
    }
    for key, dist in packages.items():
        try:
            info[key] = pkg_version(dist)
        except Exception:
            info[key] = "–"
    return info


ENV = environment_info()
SUMMARY["env"] = {k: str(v) for k, v in ENV.items()}
show(pd.Series(ENV, name="Môi trường"))

# %% [markdown]
# ### Kiểm tra định dạng số kiểu Việt Nam
# Báo cáo dùng dấu phẩy thập phân và dấu chấm phân nghìn; mọi bảng sinh ra đều đi qua `fmt_vi`.

# %%
def test_fmt_vi():
    assert fmt_vi(0.6241, 3) == "0,624"
    assert fmt_vi(18281, 0) == "18.281"
    assert fmt_vi(0.1314, 2, percent=True) == "13,14%"
    assert fmt_vi(2.08e10, 2) == "20.800.000.000,00"
    assert fmt_vi(-0.0004, 4) == "−0,0004"                     # dau tru dung chuan in an
    assert fmt_en(0.1314, 2, percent=True) == "13.14%"
    assert tick_decimals([0, 0.005, 0.01, 0.015]) == 3 and tick_decimals([0, 0.025, 0.05]) == 3
    assert tick_decimals([0, 0.05, 0.1]) == 2 and tick_decimals([0, 2, 4]) == 0 and tick_decimals([0.3]) == 0


test_fmt_vi()
print("test_fmt_vi: đạt")

# %% [markdown]
# ## 1. Dữ liệu và phân tích khám phá (mục 4.2)
#
# Đọc sáu tệp CSV với kiểu dữ liệu cố định, thống kê bộ gốc và kiểm tra thiếu, trùng, mã sản phẩm lạ.

# %%
def load_instacart(data_dir: Path) -> dict:
    """Doc 6 tep CSV voi kieu du lieu co dinh (so nguyen nho de tiet kiem bo nho)."""
    def read(name, dtype):
        return pd.read_csv(data_dir / name, dtype=dtype, engine="pyarrow")
    order_products = {"order_id": "int32", "product_id": "int32", "add_to_cart_order": "int16",
                      "reordered": "int8"}
    return {
        "orders": read("orders.csv", {"order_id": "int32", "user_id": "int32", "eval_set": "category",
                                      "order_number": "int16", "order_dow": "int8",
                                      "order_hour_of_day": "int8", "days_since_prior_order": "float32"}),
        "prior": read("order_products__prior.csv", order_products),
        "train": read("order_products__train.csv", order_products),
        "products": read("products.csv", {"product_id": "int32", "aisle_id": "int16",
                                          "department_id": "int16"}),
        "aisles": read("aisles.csv", {"aisle_id": "int16"}),
        "departments": read("departments.csv", {"department_id": "int16"}),
    }


def full_dataset_stats(data: dict) -> dict:
    orders, prior, train, products = data["orders"], data["prior"], data["train"], data["products"]
    per_user = orders.groupby("user_id").size()
    eval_counts = orders["eval_set"].value_counts()
    return {
        "n_orders": len(orders), "n_users": int(orders["user_id"].nunique()),
        "n_orders_prior": int(eval_counts.get("prior", 0)), "n_orders_train": int(eval_counts.get("train", 0)),
        "n_orders_test": int(eval_counts.get("test", 0)),
        "n_rows_prior": len(prior), "n_rows_train": len(train),
        "n_products": len(products), "n_aisles": len(data["aisles"]), "n_departments": len(data["departments"]),
        "n_products_in_prior": int(prior["product_id"].nunique()),
        "avg_basket_prior": len(prior) / prior["order_id"].nunique(),
        "missing_prior": int(prior[["order_id", "product_id"]].isna().sum().sum()),
        "duplicate_pairs_prior": int(prior.duplicated(["order_id", "product_id"]).sum()),
        "unknown_products_prior": int((~prior["product_id"].isin(products["product_id"])).sum()),
        "orders_per_user_min": int(per_user.min()), "orders_per_user_mean": float(per_user.mean()),
        "orders_per_user_max": int(per_user.max()),
    }


t0 = time.perf_counter()
DATA = load_instacart(PATHS["data_dir"])
print(f"Đọc dữ liệu: {time.perf_counter() - t0:.1f} s")
FULL_STATS = full_dataset_stats(DATA)
save_json(FULL_STATS, "eda_full")
show(pd.Series(FULL_STATS, name="Bộ dữ liệu gốc"))

# %%
# So lieu bo goc phai khop voi so dem doc lap bang DuckDB
assert FULL_STATS["n_rows_prior"] == 32_434_489
assert FULL_STATS["n_orders_prior"] == 3_214_874
assert FULL_STATS["n_orders"] == 3_421_083
assert FULL_STATS["n_products"] == 49_688
print("Số liệu bộ gốc: khớp")

# %% [markdown]
# ### Lấy mẫu và chia tập theo mã đơn hàng
# Lấy ngẫu nhiên không lặp `n_orders` order_id từ prior (seed 42), hoán vị cùng bộ sinh số rồi chia thành
# train, validation, test. `dev` = train ∪ validation là dữ liệu khai phá của mô hình cuối.

# %%
def sample_and_split(prior: pd.DataFrame, sample_cfg: dict, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    all_ids = np.sort(prior["order_id"].unique())
    chosen = rng.choice(all_ids, size=sample_cfg["n_orders"], replace=False)
    perm = rng.permutation(chosen)
    n_train, n_valid = sample_cfg["n_train"], sample_cfg["n_valid"]
    splits = {"train": np.sort(perm[:n_train]), "valid": np.sort(perm[n_train:n_train + n_valid]),
              "test": np.sort(perm[n_train + n_valid:])}
    splits["dev"] = np.sort(np.concatenate([splits["train"], splits["valid"]]))
    return splits


def assert_no_leakage(splits: dict, sample_cfg: dict) -> None:
    """Ba tap roi nhau, dung kich thuoc; dev dung bang train cong validation."""
    train, valid, test = (set(splits[k].tolist()) for k in ("train", "valid", "test"))
    assert not (train & valid) and not (train & test) and not (valid & test), "Các tập bị chồng lấn"
    assert (len(train), len(valid), len(test)) == (sample_cfg["n_train"], sample_cfg["n_valid"],
                                                   sample_cfg["n_test"])
    assert set(splits["dev"].tolist()) == train | valid
    assert len(train) + len(valid) + len(test) == sample_cfg["n_orders"]


def clean_prior(prior: pd.DataFrame, products: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """Loai dong thieu ma, dong trung (order_id, product_id), ma san pham la; ghi so dong sau tung buoc."""
    steps = [("Đọc order_products__prior", prior["order_id"].nunique(), len(prior), "")]
    before = len(prior)
    prior = prior.dropna(subset=["order_id", "product_id"])
    steps.append(("Loại dòng thiếu order_id hoặc product_id", prior["order_id"].nunique(), len(prior),
                  f"Loại {fmt_vi(before - len(prior), 0)} dòng"))
    before = len(prior)
    prior = prior.drop_duplicates(["order_id", "product_id"])
    steps.append(("Loại dòng trùng (order_id, product_id)", prior["order_id"].nunique(), len(prior),
                  f"Loại {fmt_vi(before - len(prior), 0)} dòng"))
    before = len(prior)
    prior = prior[prior["product_id"].isin(products["product_id"])]
    steps.append(("Loại dòng có product_id không có trong products.csv", prior["order_id"].nunique(),
                  len(prior), f"Loại {fmt_vi(before - len(prior), 0)} dòng"))
    return prior, steps


PRIOR, PREP_STEPS = clean_prior(DATA["prior"], DATA["products"])
SPLITS = sample_and_split(PRIOR, CFG["sample"], CFG["seeds"]["split"])
assert_no_leakage(SPLITS, CFG["sample"])
print({k: len(v) for k, v in SPLITS.items()})

# %% [markdown]
# ### Giao dịch, vocabulary và mã hóa
# Mỗi giao dịch là tập product_id của một đơn. Vocabulary gồm M sản phẩm có tần suất cao nhất trên dữ liệu
# khai phá (hòa thì product_id nhỏ hơn đứng trước). Mã hóa đưa mỗi giao dịch về bộ chỉ số sản phẩm đã sắp,
# dùng chung cho cả ba thuật toán; giao dịch rỗng sau khi lọc vẫn được giữ trong mẫu số N.

# %%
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


TX = {name: build_transactions(PRIOR, SPLITS[name]) for name in ("train", "valid", "test", "dev")}
t0 = time.perf_counter()
DEV = prepare_mining_set(TX["dev"], CFG["vocab"]["size"])
ENCODE_SECONDS = time.perf_counter() - t0
print(f"Mã hóa dữ liệu khai phá: {ENCODE_SECONDS:.2f} s; N = {DEV['N']}, |V| = {len(DEV['vocab'])}")

# %%
# Ten nganh hang tieng Viet (dung cho bao cao va xuat sang giao dien web)
DEPARTMENT_VI = {
    "produce": "Rau củ quả", "dairy eggs": "Sữa và trứng", "snacks": "Đồ ăn vặt", "beverages": "Đồ uống",
    "frozen": "Thực phẩm đông lạnh", "pantry": "Gia vị, đồ khô", "bakery": "Bánh mì, bánh ngọt",
    "deli": "Đồ nguội", "canned goods": "Đồ hộp", "dry goods pasta": "Mì, pasta khô",
    "household": "Đồ gia dụng", "meat seafood": "Thịt, hải sản", "breakfast": "Đồ ăn sáng",
    "personal care": "Chăm sóc cá nhân", "babies": "Mẹ và bé", "international": "Món quốc tế",
    "alcohol": "Đồ uống có cồn", "pets": "Thú cưng", "missing": "Chưa phân loại", "other": "Khác",
    "bulk": "Hàng cân ký",
}
assert set(DEPARTMENT_VI) == set(DATA["departments"]["department"]), "Thiếu bản dịch ngành hàng"
PRODUCTS = DATA["products"].merge(DATA["aisles"], on="aisle_id").merge(DATA["departments"], on="department_id")
PRODUCTS["department_vi"] = PRODUCTS["department"].map(DEPARTMENT_VI)
PRODUCTS = PRODUCTS.set_index("product_id").sort_index()
NAME = PRODUCTS["product_name"].to_dict()


def sample_stats(transactions: dict, vocab_set: set) -> dict:
    sizes = np.array([len(t) for t in transactions.values()])
    kept = np.array([sum(1 for p in t if p in vocab_set) for t in transactions.values()])
    counts = Counter(p for t in transactions.values() for p in t)
    n = len(sizes)
    return {
        "n_transactions": n, "n_products": len(counts), "basket_mean": float(sizes.mean()),
        "basket_median": float(np.median(sizes)), "basket_max": int(sizes.max()),
        "empty_after_vocab": int((kept == 0).sum()), "single_after_vocab": int((kept == 1).sum()),
        "eligible": int((kept >= CFG["holdout"]["min_basket"]).sum()),
        "rows": int(sizes.sum()), "rows_in_vocab": int(kept.sum()),
        "oov_rate": float(1 - kept.sum() / sizes.sum()),
        "banana_support": counts.get(CFG["eda"]["top_product_id"], 0) / n,
        "n_support_001": sum(1 for c in counts.values() if c / n >= CFG["eda"]["support_levels"][0]),
        "n_support_0001": sum(1 for c in counts.values() if c / n >= CFG["eda"]["support_levels"][1]),
    }


VOCAB_SET = set(DEV["vocab"])
STATS_DEV = sample_stats(TX["dev"], VOCAB_SET)
STATS_TEST = sample_stats(TX["test"], VOCAB_SET)
DENSITY = sum(len(t) for t in DEV["encoded"]) / (DEV["N"] * len(DEV["vocab"]))   # cong thuc (3.6)
save_json({"dev": STATS_DEV, "test": STATS_TEST, "density": DENSITY, "encode_seconds": ENCODE_SECONDS},
          "eda_sample")
show(pd.DataFrame({"dev": STATS_DEV, "test": STATS_TEST}))

# %% [markdown]
# ### Bảng cho báo cáo: môi trường, bộ dữ liệu gốc, mẫu nghiên cứu, các bước tiền xử lý

# %%
s = CFG["sample"]
env_rows = [
    ("CPU", ENV["cpu"]),
    ("Số nhân / số luồng", f"{ENV['physical_cores']} / {ENV['logical_cores']}"),
    ("RAM", f"{fmt_vi(ENV['ram_gb'], 1)} GB"),
    ("Ổ đĩa (dữ liệu và kết quả)", ENV["disk"]),
    ("Hệ điều hành", ENV["os_release"]),
    ("Python", ENV["python"]),
    ("pandas / NumPy / SciPy", f"{ENV['pandas']} / {ENV['numpy']} / {ENV['scipy']}"),
    ("mlxtend (đối chiếu kết quả)", ENV["mlxtend"]),
    ("matplotlib / networkx", f"{ENV['matplotlib']} / {ENV['networkx']}"),
    ("Đo thời gian", f"time.perf_counter; {CFG['mining']['warmup_runs']} lượt khởi động + "
                     f"{CFG['mining']['measured_runs']} lượt đo ở E1, {CFG['scalability']['measured_runs']} lượt đo "
                     "ở E2; báo trung vị và khoảng tứ phân vị"),
    ("Đo bộ nhớ", "tracemalloc, đỉnh bộ nhớ do thuật toán cấp phát, đo ở lượt riêng"),
    ("Giới hạn thời gian", f"{CFG['mining']['timeout_minutes']} phút mỗi lượt khai phá"),
    ("Seed", f"{CFG['seeds']['split']} (lấy mẫu, chia tập); {CFG['seeds']['holdout']} (tách B/H); "
             f"{CFG['seeds']['random_baseline']} (Random); "
             + ", ".join(str(x) for x in CFG['seeds']['stability']) + " (E7); "
             f"{CFG['seeds']['benchmark']} (giỏ hàng E9)"),
]
write_md_table(pd.DataFrame(env_rows, columns=["Thành phần", "Thiết lập"]), "environment",
               "Cấu hình môi trường thực nghiệm", widths=[4, 10], font=11.5)

f = FULL_STATS
full_rows = [
    ("Số đơn hàng (orders.csv)", fmt_vi(f["n_orders"], 0)),
    ("Số người dùng", fmt_vi(f["n_users"], 0)),
    ("Số đơn theo eval_set prior / train / test",
     f"{fmt_vi(f['n_orders_prior'], 0)} / {fmt_vi(f['n_orders_train'], 0)} / {fmt_vi(f['n_orders_test'], 0)}"),
    ("Số dòng order_products__prior / order_products__train",
     f"{fmt_vi(f['n_rows_prior'], 0)} / {fmt_vi(f['n_rows_train'], 0)}"),
    ("Số sản phẩm / quầy hàng / ngành hàng",
     f"{fmt_vi(f['n_products'], 0)} / {f['n_aisles']} / {f['n_departments']}"),
    ("Số sản phẩm xuất hiện trong prior", fmt_vi(f["n_products_in_prior"], 0)),
    ("Kích thước giỏ trung bình (prior)", fmt_vi(f["avg_basket_prior"], 2)),
    ("Số đơn mỗi người dùng (nhỏ nhất / trung bình / lớn nhất)",
     f"{f['orders_per_user_min']} / {fmt_vi(f['orders_per_user_mean'], 2)} / {f['orders_per_user_max']}"),
    ("Dòng thiếu mã / dòng trùng / mã sản phẩm lạ (prior)",
     f"{f['missing_prior']} / {f['duplicate_pairs_prior']} / {f['unknown_products_prior']}"),
]
write_md_table(pd.DataFrame(full_rows, columns=["Thống kê", "Giá trị"]), "eda_full",
               "Thống kê bộ dữ liệu Instacart gốc", widths=[9, 5], font=11.5)

d, t = STATS_DEV, STATS_TEST
dev_label = f"Dữ liệu khai phá ({fmt_vi(d['n_transactions'], 0)} đơn)"
test_label = f"Tập kiểm thử ({fmt_vi(t['n_transactions'], 0)} đơn)"
sample_rows = [
    ("Số sản phẩm khác nhau (trước khi lọc)", fmt_vi(d["n_products"], 0), fmt_vi(t["n_products"], 0)),
    ("Kích thước giỏ trung bình / trung vị / lớn nhất",
     f"{fmt_vi(d['basket_mean'], 2)} / {fmt_vi(d['basket_median'], 0)} / {d['basket_max']}",
     f"{fmt_vi(t['basket_mean'], 2)} / {fmt_vi(t['basket_median'], 0)} / {t['basket_max']}"),
    ("Giao dịch rỗng sau khi lọc vocabulary",
     f"{fmt_vi(d['empty_after_vocab'], 0)} ({fmt_vi(d['empty_after_vocab'] / d['n_transactions'], 2, True)})",
     f"{fmt_vi(t['empty_after_vocab'], 0)} ({fmt_vi(t['empty_after_vocab'] / t['n_transactions'], 2, True)})"),
    ("Giao dịch chỉ còn 1 sản phẩm sau khi lọc",
     f"{fmt_vi(d['single_after_vocab'], 0)} ({fmt_vi(d['single_after_vocab'] / d['n_transactions'], 2, True)})",
     f"{fmt_vi(t['single_after_vocab'], 0)} ({fmt_vi(t['single_after_vocab'] / t['n_transactions'], 2, True)})"),
    ("Tỷ lệ dòng ngoài vocabulary (OOV), công thức (3.5)", fmt_vi(d["oov_rate"], 2, True),
     fmt_vi(t["oov_rate"], 2, True)),
    ("Mật độ ma trận giao dịch ρ, công thức (3.6)", fmt_vi(DENSITY, 5), "–"),
    (f"Support của sản phẩm phổ biến nhất ({NAME[CFG['eda']['top_product_id']]})", fmt_vi(d["banana_support"], 2, True),
     fmt_vi(t["banana_support"], 2, True)),
    ("Số sản phẩm có support " + " / ".join(f"≥ {level:g}".replace(".", ",") for level in CFG["eda"]["support_levels"]),
     f"{d['n_support_001']} / {fmt_vi(d['n_support_0001'], 0)}",
     f"{t['n_support_001']} / {fmt_vi(t['n_support_0001'], 0)}"),
]
write_md_table(pd.DataFrame(sample_rows, columns=["Thống kê", dev_label, test_label]), "eda_sample",
               "Thống kê mẫu nghiên cứu sau khi lấy mẫu và lọc vocabulary", widths=[7, 4, 4], font=11)

rows_of = lambda name: sum(len(tx) for tx in TX[name].values())
prep_rows = [(step, fmt_vi(n_orders, 0), fmt_vi(n_rows, 0), note) for step, n_orders, n_rows, note in PREP_STEPS]
prep_rows += [
    (f"Lấy mẫu ngẫu nhiên (seed {CFG['seeds']['split']})", fmt_vi(s["n_orders"], 0),
     fmt_vi(rows_of("train") + rows_of("valid") + rows_of("test"), 0), "Theo order_id"),
    ("Tập huấn luyện (train)", fmt_vi(s["n_train"], 0), fmt_vi(rows_of("train"), 0), "Chọn tham số"),
    ("Tập kiểm định (validation)", fmt_vi(s["n_valid"], 0), fmt_vi(rows_of("valid"), 0), "Chọn tham số"),
    ("Tập kiểm thử (test)", fmt_vi(s["n_test"], 0), fmt_vi(rows_of("test"), 0), "Đánh giá một lần"),
    (f"Dữ liệu khai phá sau khi lọc {fmt_vi(len(DEV['vocab']), 0)} sản phẩm", fmt_vi(d["n_transactions"], 0),
     fmt_vi(d["rows_in_vocab"], 0),
     f"Giữ {fmt_vi(d['empty_after_vocab'], 0)} giao dịch rỗng trong mẫu số"),
    ("Tập kiểm thử sau khi lọc vocabulary", fmt_vi(t["n_transactions"], 0), fmt_vi(t["rows_in_vocab"], 0),
     f"{fmt_vi(t['eligible'], 0)} đơn đủ điều kiện (≥ 2 sản phẩm)"),
]
write_md_table(pd.DataFrame(prep_rows, columns=["Bước", "Số đơn hàng", "Số dòng", "Ghi chú"]),
               "preprocessing_steps", "Số đơn hàng và số dòng còn lại sau từng bước tiền xử lý",
               widths=[6.4, 2.4, 2.6, 4.4], font=11)
SUMMARY["data"] = {"n_dev": fmt_vi(d["n_transactions"], 0), "n_test": fmt_vi(t["n_transactions"], 0),
                   "eligible_test": fmt_vi(t["eligible"], 0), "oov_test": fmt_vi(t["oov_rate"], 2, True),
                   "banana_support": fmt_vi(d["banana_support"], 2, True), "density": fmt_vi(DENSITY, 5),
                   "empty_dev": fmt_vi(d["empty_after_vocab"], 0)}

# %% [markdown]
# ### Hình 4.1–4.4: phân bố kích thước giỏ, tần suất sản phẩm, sản phẩm và ngành hàng phổ biến

# %%
sizes = pd.Series([len(tx) for tx in TX["dev"].values()])
dist = sizes.clip(upper=50).value_counts().sort_index()
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.bar(dist.index, dist.values, color=SERIES[0], width=0.8)
ax.set_xlabel("Số sản phẩm trong đơn (giá trị 50 gộp các đơn từ 50 sản phẩm trở lên)")
ax.set_ylabel("Số đơn hàng")
ax.yaxis.set_major_formatter(vi_formatter(0))
ax.text(0.98, 0.92, f"Trung bình {fmt_vi(sizes.mean(), 2)}; trung vị {fmt_vi(sizes.median(), 0)}",
        transform=ax.transAxes, ha="right", color=INK2)
save_fig(fig, "fig4_1_basket_size")

counts_all = Counter(p for tx in TX["dev"].values() for p in tx)
freq = np.array(sorted(counts_all.values(), reverse=True))
fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.loglog(np.arange(1, len(freq) + 1), freq, color=SERIES[0], lw=2)
vocab_cut = min(len(DEV["vocab"]), len(freq))
ax.axvline(vocab_cut, color=SERIES[1], lw=1.2, ls=(0, (4, 3)))
ax.text(vocab_cut * 1.1, freq.max() / 3, f"Ranh giới vocabulary\n(hạng {fmt_vi(vocab_cut, 0)})", color=SERIES[1])
for support in (0.0005, 0.01):
    level = math.ceil(support * DEV["N"])
    ax.axhline(level, color=MUTED, lw=1, ls=(0, (2, 2)))
    ax.text(1.2, level * 1.15, rf"$\sigma_{{min}}$ = {fmt_vi(level, 0)} (support {fmt_vi(support, 4)})",
            color=INK2, fontsize=10)
ax.set_xlabel("Thứ hạng sản phẩm theo tần suất (thang log)")
ax.set_ylabel("Số đơn chứa sản phẩm (thang log)")
save_fig(fig, "fig4_2_product_frequency")

top = counts_all.most_common(20)[::-1]
fig, ax = plt.subplots(figsize=(7.2, 5.2))
values = [c / DEV["N"] for _, c in top]
ax.barh([NAME[p] for p, _ in top], values, color=SERIES[0], height=0.7)
for y, v in enumerate(values):
    ax.text(v, y, " " + fmt_vi(v, 2, True), va="center", color=INK2, fontsize=10)
ax.xaxis.set_major_formatter(vi_formatter(0, percent=True))
ax.set_xlabel("Support (tỷ lệ đơn hàng chứa sản phẩm)")
ax.grid(axis="y", visible=False)
ax.set_xlim(0, max(values) * 1.18)
save_fig(fig, "fig4_3_top_products")

dept_counts = Counter(PRODUCTS.at[p, "department_vi"] for tx in TX["dev"].values() for p in tx)
dept = pd.Series(dept_counts).sort_values() / sum(dept_counts.values())
fig, ax = plt.subplots(figsize=(7.2, 5.4))
ax.barh(dept.index, dept.values, color=SERIES[0], height=0.7)
for y, v in enumerate(dept.values):
    ax.text(v, y, " " + fmt_vi(v, 1, True), va="center", color=INK2, fontsize=10)
ax.xaxis.set_major_formatter(vi_formatter(0, percent=True))
ax.set_xlabel("Tỷ lệ lượt mua theo ngành hàng")
ax.grid(axis="y", visible=False)
ax.set_xlim(0, dept.max() * 1.15)
save_fig(fig, "fig4_4_departments")

# %% [markdown]
# ## 2. Ba thuật toán khai phá và sinh luật (mục 4.3.1)
#
# Ba thuật toán nhận cùng đầu vào là danh sách giao dịch đã mã hóa (mỗi giao dịch là bộ chỉ số sản phẩm đã
# sắp tăng) và trả về cùng một kiểu kết quả: từ điển ánh xạ mỗi tập mục phổ biến, viết thành bộ chỉ số tăng
# dần, đến số đếm σ của nó, với độ dài không quá max_len. Ngưỡng support tương đối được đổi thành số đếm tối
# thiểu σ_min theo (2.15). Trong lúc chạy, thuật toán kiểm tra hạn chót và dừng bằng ngoại lệ `MiningTimeout`
# khi vượt `timeout_minutes` của `config.yaml`.

# %%
class MiningTimeout(Exception):
    """Khai pha chay qua han chot (mining.timeout_minutes trong config.yaml)."""


def check_deadline(deadline: float | None) -> None:
    if deadline is not None and time.perf_counter() > deadline:
        raise MiningTimeout


def support_to_count(min_support: float, n_transactions: int) -> int:
    """sigma_min = ceil(min_support * N), cong thuc (2.15); lam tron truoc de tranh sai so dau phay dong."""
    return math.ceil(round(min_support * n_transactions, 9))


# %% [markdown]
# ### Apriori
# Duyệt theo mức như Thuật toán 2.1. `apriori_gen` sinh ứng viên C_k theo (2.14): nối hai tập của L_(k−1)
# có chung k − 2 mục đầu, rồi cắt tỉa ứng viên có tập con k − 1 mục không phổ biến. Số đếm của ứng viên có
# được bằng cách liệt kê các tập con k mục của từng giao dịch (đã lọc theo L_1) và tra trong bảng ứng viên.

# %%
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


# %% [markdown]
# ### FP-Growth
# Quét dữ liệu hai lần để dựng FP-tree (mục trong mỗi giao dịch sắp theo tần suất giảm dần, hòa thì chỉ số
# nhỏ đứng trước), sau đó khai phá đệ quy trên cơ sở mẫu điều kiện như Thuật toán 2.2 và dừng khi tập mục đạt
# max_len.

# %%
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


# %% [markdown]
# ### ECLAT
# Biểu diễn dọc: tidset của mỗi mục phổ biến là một số nguyên Python dùng như chuỗi bit (bit j bật khi giao
# dịch j chứa mục). Theo (2.16), tidset của tập mở rộng là phép AND và số đếm là số bit 1 (`int.bit_count`).
# Thuật toán duyệt theo chiều sâu trong từng lớp tương đương có chung tiền tố.

# %%
def eclat(transactions: list[tuple], n_items: int, min_count: int, max_len: int,
          deadline: float | None = None) -> dict:
    """ECLAT voi tidset dang chuoi bit."""
    check_deadline(deadline)
    n = len(transactions)
    rows = [[] for _ in range(n_items)]
    for j, t in enumerate(transactions):
        for i in t:
            rows[i].append(j)
    result, members = {}, []
    for i, tids in enumerate(rows):
        if len(tids) >= min_count:
            bits = np.zeros(n, dtype=bool)
            bits[tids] = True
            members.append((i, int.from_bytes(np.packbits(bits, bitorder="little").tobytes(), "little")))
            result[(i,)] = len(tids)

    def extend(prefix: tuple, members: list) -> None:
        # members: cac (muc, tidset) cung tien to prefix, muc tang dan
        for a, (item_a, tid_a) in enumerate(members):
            check_deadline(deadline)
            itemset = prefix + (item_a,)
            children = []
            for item_b, tid_b in members[a + 1:]:
                tid_ab = tid_a & tid_b                          # cong thuc (2.16)
                count = tid_ab.bit_count()
                if count >= min_count:
                    result[itemset + (item_b,)] = count
                    children.append((item_b, tid_ab))
            if len(itemset) + 2 <= max_len and len(children) > 1:
                extend(itemset, children)

    if max_len >= 2:
        extend((), members)
    return result


# %% [markdown]
# ### Sinh luật
# Từ mỗi tập phổ biến Z có ít nhất hai mục, sinh các luật X → y với hệ quả một sản phẩm (|Y| = 1), confidence
# theo (2.5) và lift theo (2.6). Chỉ giữ luật đạt ngưỡng confidence và có lift > 1.

# %%
RULE_COLUMNS = ["antecedent", "consequent", "support_count", "support", "confidence", "lift"]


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


# %% [markdown]
# ### Đo thời gian và bộ nhớ
# Mỗi cấu hình chạy `warmup_runs` lượt khởi động rồi `measured_runs` lượt đo bằng `time.perf_counter`, báo
# trung vị và khoảng tứ phân vị (Q1, Q3). Đỉnh bộ nhớ đo ở một lượt riêng với `tracemalloc` vì công cụ này làm
# chậm chương trình. Lượt nào vượt hạn chót thì dừng và ghi trạng thái `timeout`.

# %%
def measure_run(fn, kwargs: dict, warmup: int, runs: int,
                timeout_minutes: float = CFG["mining"]["timeout_minutes"]) -> dict:
    def run_once():
        gc.collect()
        deadline = time.perf_counter() + timeout_minutes * 60
        start = time.perf_counter()
        output = fn(**kwargs, deadline=deadline)
        return output, time.perf_counter() - start

    seconds = []
    try:
        for i in range(warmup + runs):
            result, elapsed = run_once()
            if i >= warmup:
                seconds.append(elapsed)
    except MiningTimeout:
        return {"status": "timeout", "median_s": None, "q1_s": None, "q3_s": None, "peak_mb": None,
                "result": None}
    tracemalloc.start()
    try:
        run_once()
        peak_mb = tracemalloc.get_traced_memory()[1] / 2**20
    except MiningTimeout:
        peak_mb = None                  # rieng luot do bo nho (cham hon) vuot han chot
    finally:
        tracemalloc.stop()
    q1, median, q3 = np.percentile(seconds, [25, 50, 75])
    return {"status": "ok", "median_s": float(median), "q1_s": float(q1), "q3_s": float(q3),
            "peak_mb": peak_mb, "result": result}


# %% [markdown]
# ### Kiểm chứng tính đúng đắn
# Trên dữ liệu ví dụ của Bảng 2.2 với σ_min = 2 (cũng là ca kiểm thử TC10): cả ba thuật toán phải trả đúng tám
# tập phổ biến của Hình 2.5, các luật phải có confidence và lift như Bảng 2.3. Sau đó đối chiếu với hàm
# `fpgrowth` của thư viện mlxtend trên dữ liệu thật.

# %%
TOY_NAMES = ["Bánh mì", "Sữa", "Trứng", "Bơ"]          # chi so theo tan suat giam dan: 5, 4, 3, 2
TOY_RAW = [{"Sữa", "Bánh mì", "Bơ"}, {"Sữa", "Bánh mì"}, {"Bánh mì", "Trứng"}, {"Sữa", "Trứng"},
           {"Sữa", "Bánh mì", "Trứng"}, {"Bánh mì", "Bơ"}]
TOY = [tuple(sorted(TOY_NAMES.index(x) for x in t)) for t in TOY_RAW]
TOY_EXPECTED = {(0,): 5, (1,): 4, (2,): 3, (3,): 2, (0, 1): 3, (0, 2): 2, (0, 3): 2, (1, 2): 2}

for algorithm in (apriori, fpgrowth, eclat):
    found = algorithm(TOY, n_items=4, min_count=2, max_len=3)
    assert found == TOY_EXPECTED, (algorithm.__name__, found)
    try:
        algorithm(TOY, n_items=4, min_count=2, max_len=3, deadline=time.perf_counter() - 1)
        raise AssertionError(f"{algorithm.__name__} không dừng khi quá hạn chót")
    except MiningTimeout:
        pass

all_rules = generate_rules(TOY_EXPECTED, n_transactions=6, min_confidence=0.0, min_lift=0.0)
by_pair = {(r.antecedent, r.consequent): r for r in all_rules.itertuples()}
milk_bread = by_pair[((1,), 0)]
assert abs(milk_bread.confidence - 0.75) < 1e-9 and abs(milk_bread.lift - 0.9) < 1e-9
butter_bread, bread_butter = by_pair[((3,), 0)], by_pair[((0,), 3)]
assert abs(butter_bread.confidence - 1.0) < 1e-9 and abs(butter_bread.lift - 1.2) < 1e-9
assert abs(bread_butter.confidence - 0.4) < 1e-9 and abs(bread_butter.lift - 1.2) < 1e-9
kept = generate_rules(TOY_EXPECTED, n_transactions=6, min_confidence=0.0)   # mac dinh lift > 1
assert set(zip(kept.antecedent, kept.consequent)) == {((3,), 0), ((0,), 3)}

toy_kwargs = {"transactions": TOY, "n_items": 4, "min_count": 2, "max_len": 3}
measured = measure_run(apriori, toy_kwargs, warmup=1, runs=3)
assert measured["status"] == "ok" and measured["result"] == TOY_EXPECTED
assert measured["q1_s"] <= measured["median_s"] <= measured["q3_s"] and measured["peak_mb"] > 0
late = measure_run(apriori, toy_kwargs, warmup=1, runs=3, timeout_minutes=-1)   # han chot da qua
assert late["status"] == "timeout" and late["result"] is None
print("Kiểm chứng trên dữ liệu ví dụ (Bảng 2.2, 2.3): đạt")


# %%
def transaction_matrix(transactions: list[tuple], n_items: int, dtype=bool) -> sparse.csr_matrix:
    """Ma tran thua giao dich x san pham tu cac giao dich da ma hoa."""
    lengths = np.fromiter((len(t) for t in transactions), dtype=np.int64, count=len(transactions))
    indptr = np.concatenate(([0], np.cumsum(lengths)))
    indices = np.fromiter((i for t in transactions for i in t), dtype=np.int64, count=int(indptr[-1]))
    return sparse.csr_matrix((np.ones(len(indices), dtype=dtype), indices, indptr),
                             shape=(len(transactions), n_items))


def mlxtend_itemsets(transactions: list[tuple], n_items: int, min_support: float, max_len: int) -> dict:
    """Tap pho bien theo mlxtend.fpgrowth (ma tran giao dich x san pham kieu bool, dang thua);
    so dem khoi phuc tu support: sigma = support * N."""
    frame = pd.DataFrame.sparse.from_spmatrix(transaction_matrix(transactions, n_items), columns=range(n_items))
    found = mlxtend_fpgrowth(frame, min_support=min_support, max_len=max_len)
    n = len(transactions)
    return {tuple(sorted(s)): round(v * n) for s, v in zip(found["itemsets"], found["support"])}


# %%
# Doi chieu voi mlxtend tren du lieu khai pha that, truoc khi chay E1 o moi muc support
for support in CFG["mining"]["crosscheck_supports"]:
    min_count = support_to_count(support, DEV["N"])
    reference = mlxtend_itemsets(DEV["encoded"], len(DEV["vocab"]), support, CFG["mining"]["max_len"])
    for algorithm in (apriori, fpgrowth, eclat):
        found = algorithm(DEV["encoded"], len(DEV["vocab"]), min_count, CFG["mining"]["max_len"])
        assert found == reference, (algorithm.__name__, support, len(found), len(reference))
    by_len = Counter(len(s) for s in reference)
    print(f"support {fmt_vi(support, 3)} (σ_min = {min_count}): ba thuật toán khớp mlxtend, "
          f"{by_len[1]} / {by_len[2]} / {by_len[3]} tập 1 / 2 / 3 mục")

# %% [markdown]
# ## 3. Chi phí khai phá: E1, E2 (mục 4.4.1, 4.4.2)
#
# E1 so sánh ba thuật toán trên dữ liệu khai phá 80.000 đơn (train + validation, vocabulary của chính tập này)
# ở bảy mức support. Mỗi cấu hình chạy 1 lượt khởi động và 5 lượt đo; tập mục của ba thuật toán được so khớp
# với mlxtend. Thời gian mã hóa dữ liệu, dùng chung cho ba thuật toán, được ghi riêng.

# %%
ALGORITHMS = {"apriori": apriori, "fpgrowth": fpgrowth, "eclat": eclat}
ALGO_LABEL = {"apriori": "Apriori", "fpgrowth": "FP-Growth", "eclat": "ECLAT"}
ALGO_MARKER = {"apriori": "o", "fpgrowth": "s", "eclat": "^"}
LENGTHS = range(1, CFG["mining"]["max_len"] + 1)


def fmt_support(value: float) -> str:
    return np.format_float_positional(value, trim="-").replace(".", ",")


def ratio(a, b):
    """a / b, tra None khi thieu so lieu (vi du qua han chot)."""
    if a is None or b is None or pd.isna(a) or pd.isna(b) or b <= 0:
        return None
    return a / b


def benchmark_mining(mining_set: dict, support: float, runs: int, encode_s: float) -> tuple[list, dict]:
    """Do ca ba thuat toan tren mot tap khai pha o mot muc support. Tra ve cac dong ket qua va tap muc tim
    duoc cua tung thuat toan (None neu qua han chot)."""
    min_count = support_to_count(support, mining_set["N"])
    kwargs = {"transactions": mining_set["encoded"], "n_items": len(mining_set["vocab"]),
              "min_count": min_count, "max_len": CFG["mining"]["max_len"]}
    rows, found = [], {}
    for name in CFG["mining"]["algorithms"]:
        measured = measure_run(ALGORITHMS[name], kwargs, CFG["mining"]["warmup_runs"], runs)
        found[name] = measured.pop("result")
        by_len = Counter(len(s) for s in found[name]) if found[name] is not None else None
        rows.append({"algorithm": name, "n_transactions": mining_set["N"], "min_support": support,
                     "min_count": min_count,
                     **{f"n_len{k}": by_len[k] if by_len else None for k in LENGTHS},
                     "n_itemsets": sum(by_len.values()) if by_len else None,
                     "encode_s": encode_s, **measured})
        print(f"N = {mining_set['N']}, support {fmt_support(support)}, {ALGO_LABEL[name]}: "
              f"{measured['status']}, trung vị {fmt_vi(measured['median_s'], 3)} s, "
              f"bộ nhớ {fmt_vi(measured['peak_mb'], 1)} MB")
    return rows, found


# %%
e1_rows, e1_check = [], []
for support in CFG["mining"]["min_support_grid"]:
    rows, found = benchmark_mining(DEV, support, CFG["mining"]["measured_runs"], ENCODE_SECONDS)
    e1_rows += rows
    reference = mlxtend_itemsets(DEV["encoded"], len(DEV["vocab"]), support, CFG["mining"]["max_len"])
    by_len = Counter(len(s) for s in reference)
    timeouts = [ALGO_LABEL[name] for name, items in found.items() if items is None]
    match = all(items == reference for items in found.values() if items is not None)
    note = ("Khớp" if match else "Lệch") + (f" ({', '.join(timeouts)} quá giờ)" if timeouts else "")
    e1_check.append({"min_support": support, "min_count": rows[0]["min_count"],
                     **{f"n_len{k}": by_len[k] for k in LENGTHS}, "n_itemsets": len(reference),
                     "match": match, "note": note})
    del found, reference
E1 = pd.DataFrame(e1_rows)
E1_CHECK = pd.DataFrame(e1_check)
save_csv(E1, "e1_mining")
save_csv(E1_CHECK, "e1_itemset_check")
assert E1_CHECK["match"].all(), "Tập mục của ba thuật toán lệch với mlxtend"
show(E1_CHECK)

# %%
# Bang cho bao cao: so khop tap muc (muc 4.3.1) va thoi gian, bo nho (muc 4.4.1)
check_table = pd.DataFrame({
    "min_support": [fmt_support(s) for s in E1_CHECK["min_support"]],
    "$\\sigma_{min}$": [fmt_vi(c, 0) for c in E1_CHECK["min_count"]],
    **{f"Tập {k} mục": [fmt_vi(c, 0) for c in E1_CHECK[f"n_len{k}"]] for k in LENGTHS},
    "Tổng": [fmt_vi(c, 0) for c in E1_CHECK["n_itemsets"]],
    "Apriori, FP-Growth, ECLAT so với mlxtend": E1_CHECK["note"],
})
write_md_table(check_table, "e1_itemset_check",
               f"Số tập mục phổ biến theo độ dài trên {fmt_vi(DEV['N'], 0)} giao dịch và kết quả so khớp với "
               "mlxtend (so khớp cả tập mục lẫn số đếm)", widths=[2.8, 1.5, 1.8, 1.8, 1.8, 1.7, 4.4], font=11)

timeout_text = f"> {CFG['mining']['timeout_minutes']} phút"
mining_table = []
for support in CFG["mining"]["min_support_grid"]:
    group = E1[E1["min_support"] == support].set_index("algorithm")
    for i, name in enumerate(CFG["mining"]["algorithms"]):
        r = group.loc[name]
        ok = r["status"] == "ok"
        mining_table.append({
            "min_support": fmt_support(support) if i == 0 else "",
            "Thuật toán": ALGO_LABEL[name],
            "Thời gian (s)": fmt_vi(r["median_s"], 2) if ok else timeout_text,
            "Q1–Q3 (s)": f"{fmt_vi(r['q1_s'], 2)}–{fmt_vi(r['q3_s'], 2)}" if ok else "–",
            "Bộ nhớ đỉnh (MB)": fmt_vi(r["peak_mb"], 1),
            "Speedup": fmt_vi(ratio(group.at["apriori", "median_s"], r["median_s"]), 2),
            "MemRatio": fmt_vi(ratio(group.at["apriori", "peak_mb"], r["peak_mb"]), 2),
        })
write_md_table(pd.DataFrame(mining_table), "e1_mining",
               f"Thời gian khai phá và bộ nhớ đỉnh trên {fmt_vi(DEV['N'], 0)} giao dịch (trung vị của "
               f"{CFG['mining']['measured_runs']} lượt đo; Speedup và MemRatio so với Apriori theo @eq:speedup)",
               widths=[2.8, 2.3, 1.9, 2.6, 2.2, 1.9, 2.3], font=11)


def e1_point(support: float) -> dict:
    """Cac so lieu E1 tai mot muc support, da dinh dang cho bao cao."""
    group = E1[E1["min_support"] == support].set_index("algorithm")
    check = E1_CHECK.set_index("min_support").loc[support]
    out = {"support": fmt_support(support), "min_count": fmt_vi(check["min_count"], 0),
           "n_itemsets": fmt_vi(check["n_itemsets"], 0)}
    for name in CFG["mining"]["algorithms"]:
        speedup = ratio(group.at["apriori", "median_s"], group.at[name, "median_s"])
        memratio = ratio(group.at["apriori", "peak_mb"], group.at[name, "peak_mb"])
        out[f"{name}_s"] = fmt_vi(group.at[name, "median_s"], 2)
        out[f"{name}_mb"] = fmt_vi(group.at[name, "peak_mb"], 1)
        out[f"speedup_{name}"] = fmt_vi(speedup, 2)
        out[f"memratio_{name}"] = fmt_vi(memratio, 2)
        # dinh dang tieng Anh cho phan Abstract
        out[f"{name}_s_en"] = fmt_en(group.at[name, "median_s"], 2)
        out[f"speedup_{name}_en"] = fmt_en(speedup, 2)
        out[f"memratio_{name}_en"] = fmt_en(memratio, 2)
    return out


grid = CFG["mining"]["min_support_grid"]
SUMMARY["e1"] = {"n_transactions": fmt_vi(DEV["N"], 0), "encode_s": fmt_vi(ENCODE_SECONDS, 2),
                 "all_match": bool(E1_CHECK["match"].all()), "lowest": e1_point(min(grid)),
                 "highest": e1_point(max(grid))}
show(pd.DataFrame(mining_table))

# %% [markdown]
# ### Hình 4.5–4.6: thời gian và bộ nhớ theo min_support (trục tung thang log)

# %%
def log_formatter():
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda v, _pos: fmt_vi(v, max(0, -math.floor(math.log10(v)))) if v > 0 else "")


def spread_labels(values: list, gap: float) -> list:
    """Vi tri nhan khong chong nhau: cac nhan qua gan duoc gom cum va dan deu quanh trung binh cua cum.
    Nhan va tra ve theo thu tu tang dan."""
    clusters = []
    for value in values:
        clusters.append([value])
        while len(clusters) > 1:
            lower, upper = clusters[-2], clusters[-1]
            top = np.mean(lower) + (len(lower) - 1) / 2 * gap
            bottom = np.mean(upper) - (len(upper) - 1) / 2 * gap
            if bottom - top >= gap:
                break
            clusters[-2:] = [lower + upper]
    return [np.mean(c) + (i - (len(c) - 1) / 2) * gap for c in clusters for i in range(len(c))]


def label_line_ends(ax, ends: list) -> None:
    """Nhan truc tiep ben phai moi duong (ten, gia tri y cuoi tren truc log), khong chong nhau."""
    low, high = (math.log10(v) for v in ax.get_ylim())
    items = sorted((math.log10(y), text) for text, y in ends)
    positions = spread_labels([v for v, _ in items], 0.07 * (high - low))
    for position, (_, text) in zip(positions, items):
        ax.text(1.02, 10 ** position, text, transform=ax.get_yaxis_transform(), va="center", color=INK2)


def plot_by_algorithm(df: pd.DataFrame, x: str, y: str, ticks: list, tick_labels: list, xlabel: str,
                      ylabel: str, name: str, spread: bool) -> None:
    """Moi thuat toan mot duong (mau va ky hieu co dinh), hai truc thang log; spread ve khoang Q1-Q3."""
    from matplotlib.ticker import LogLocator, NullFormatter, NullLocator
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ends = []
    for idx, algo in enumerate(CFG["mining"]["algorithms"]):
        part = df[(df["algorithm"] == algo) & (df["status"] == "ok")].sort_values(x)
        if part.empty:
            continue
        yerr = [part[y] - part["q1_s"], part["q3_s"] - part[y]] if spread else None
        ax.errorbar(part[x], part[y], yerr=yerr, color=SERIES[idx], marker=ALGO_MARKER[algo], ms=7, lw=2,
                    capsize=3, elinewidth=1, label=ALGO_LABEL[algo])
        ends.append((ALGO_LABEL[algo], part[y].iloc[-1]))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticks(ticks, tick_labels)
    ax.yaxis.set_major_formatter(log_formatter())
    low, high = ax.get_ylim()
    if math.log10(high / low) < 2:      # it hon hai bac: ghi them nhan o cac moc 2 va 5
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=(2, 5)))
        ax.yaxis.set_minor_formatter(log_formatter())
    else:
        ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=max(1, len(ends)))
    label_line_ends(ax, ends)
    save_fig(fig, name)


plot_by_algorithm(E1, "min_support", "median_s", grid, [fmt_support(s) for s in grid],
                  "min_support (thang log)", "Thời gian khai phá, trung vị (giây, thang log)",
                  "fig4_5_mining_time", spread=True)
plot_by_algorithm(E1, "min_support", "peak_mb", grid, [fmt_support(s) for s in grid],
                  "min_support (thang log)", "Bộ nhớ đỉnh (MB, thang log)", "fig4_6_mining_memory", spread=False)

# %% [markdown]
# ### E2 – Khả năng mở rộng (mục 4.4.2)
# Lấy mẫu lồng nhau từ toàn bộ đơn prior với seed chia dữ liệu: mẫu N đơn là N phần tử đầu của cùng một hoán vị,
# nên mẫu nhỏ nằm trong mẫu lớn. Mỗi mẫu có vocabulary 5.000 sản phẩm của riêng nó; min_support cố định.
# Độ dốc của đường hồi quy log(thời gian) theo log(N) cho biết thời gian tăng nhanh hay chậm hơn tuyến tính.

# %%
scal = CFG["scalability"]
nested_order = np.random.default_rng(CFG["seeds"]["split"]).permutation(np.sort(PRIOR["order_id"].unique()))
e2_rows = []
for n_orders in scal["n_orders"]:
    transactions = build_transactions(PRIOR, np.sort(nested_order[:n_orders]))
    t0 = time.perf_counter()
    mining_set = prepare_mining_set(transactions, CFG["vocab"]["size"])
    rows, _ = benchmark_mining(mining_set, scal["min_support"], scal["measured_runs"], time.perf_counter() - t0)
    e2_rows += rows
    del transactions, mining_set
E2 = pd.DataFrame(e2_rows)
save_csv(E2, "e2_scalability")

e2_summary = {"support": fmt_support(scal["min_support"]), "n_min": fmt_vi(min(scal["n_orders"]), 0),
              "n_max": fmt_vi(max(scal["n_orders"]), 0)}
for name in CFG["mining"]["algorithms"]:
    part = E2[(E2["algorithm"] == name) & (E2["status"] == "ok")].sort_values("n_transactions")
    if part.empty:                      # moi muc N deu qua han chot
        e2_summary[name] = None
        continue
    slope = (np.polyfit(np.log10(part["n_transactions"]), np.log10(part["median_s"]), 1)[0]
             if len(part) > 1 else None)
    e2_summary[name] = {"slope": fmt_vi(slope, 2), "time_max_s": fmt_vi(part["median_s"].iloc[-1], 2),
                        "growth": fmt_vi(ratio(part["median_s"].iloc[-1], part["median_s"].iloc[0]), 1)}
SUMMARY["e2"] = e2_summary
e2_table = []                           # bang day du cho Phu luc B
for n_tx, group in E2.groupby("n_transactions", sort=True):
    group = group.set_index("algorithm")
    for i, name in enumerate(CFG["mining"]["algorithms"]):
        r = group.loc[name]
        ok = r["status"] == "ok"
        e2_table.append({
            "Số giao dịch N": fmt_vi(n_tx, 0) if i == 0 else "",
            "min_count": fmt_vi(r["min_count"], 0) if i == 0 else "",
            "Thuật toán": ALGO_LABEL[name],
            "Số tập mục": fmt_vi(r["n_itemsets"], 0) if ok else "–",
            "Thời gian (s)": fmt_vi(r["median_s"], 2) if ok else timeout_text,
            "Q1–Q3 (s)": f"{fmt_vi(r['q1_s'], 2)}–{fmt_vi(r['q3_s'], 2)}" if ok else "–",
            "Bộ nhớ đỉnh (MB)": fmt_vi(r["peak_mb"], 1),
        })
write_md_table(pd.DataFrame(e2_table), "e2_scalability",
               f"Thời gian khai phá và bộ nhớ đỉnh theo số giao dịch tại min_support = "
               f"{fmt_support(scal['min_support'])} (trung vị của {scal['measured_runs']} lượt đo)",
               widths=[2.6, 2.2, 2.3, 2.1, 2.0, 2.6, 2.2], font=11)
show(E2[["algorithm", "n_transactions", "min_count", "n_itemsets", "encode_s", "median_s", "peak_mb", "status"]])
show(pd.DataFrame({k: v for k, v in e2_summary.items() if isinstance(v, dict)}))

n_ticks = scal["n_orders"]
plot_by_algorithm(E2, "n_transactions", "median_s", n_ticks, [fmt_vi(n, 0) for n in n_ticks],
                  "Số giao dịch N (thang log)", "Thời gian khai phá, trung vị (giây, thang log)",
                  "fig4_7_scalability", spread=True)

# %% [markdown]
# ## 4. Bộ gợi ý, độ đo và kiểm định (mục 3.7–3.9, 4.3.3)
#
# ### Truy vấn đánh giá
# Với mỗi đơn đánh giá, chỉ phần sản phẩm thuộc vocabulary T′ = T ∩ V được xét; đơn đủ điều kiện khi |T′| ≥ 2.
# Tập mục tiêu H gồm max(1, ⌊0,2·|T′|⌋) sản phẩm chọn ngẫu nhiên từ T′ (seed 43, duyệt đơn theo order_id tăng
# dần), phần còn lại là giỏ quan sát B, theo (3.4). Tỷ lệ OOV tính theo (3.5).

# %%
class Query(NamedTuple):
    order_id: int
    basket: tuple          # gio quan sat B, product_id tang dan
    targets: frozenset     # tap muc tieu H


def make_queries(transactions: dict, vocab, target_ratio: float, min_basket: int, seed: int) -> list[Query]:
    vocab_set, rng, queries = set(vocab), np.random.default_rng(seed), []
    for order_id in sorted(transactions):
        kept = sorted(p for p in transactions[order_id] if p in vocab_set)       # T' = T giao V
        if len(kept) < min_basket:
            continue
        n_targets = max(1, math.floor(round(target_ratio * len(kept), 9)))
        targets = frozenset(rng.choice(kept, size=n_targets, replace=False).tolist())
        queries.append(Query(order_id, tuple(p for p in kept if p not in targets), targets))
    return queries


def oov_rate(transactions: dict, vocab) -> float:
    """Cong thuc (3.5): ty le luot mua thuoc san pham ngoai vocabulary."""
    vocab_set = set(vocab)
    total = sum(len(t) for t in transactions.values())
    return sum(1 for t in transactions.values() for p in t if p not in vocab_set) / total


# %% [markdown]
# ### Bộ gợi ý bằng luật và các phương pháp đối chứng
# `RuleRecommender` cài đặt Thuật toán 3.1: chỉ mục ngược (3.1), lọc luật kích hoạt (3.2), tính điểm theo một
# trong sáu hàm điểm của E5, sắp xếp với quy tắc phân xử hòa (confidence giảm, support_count giảm, product_id
# tăng) và, nếu `fill=True`, lấp đầy bằng Top-Popular theo (3.10). Mọi bộ gợi ý làm việc trên product_id và trả
# về danh sách (sản phẩm, điểm, nguồn).

# %%
SCORING_MODE = {"conf": "max", "lift": "max", "conf_lift": "max", "weighted_max": "max",
                "weighted_sum": "sum", "noisy_or": "noisy_or"}


def popular_items(mining_set: dict) -> list[tuple[int, float]]:
    """Danh sach pho bien (3.11): (product_id, pop) voi pop = sigma({y}) / N; vocabulary da sap theo thu tu nay."""
    return [(p, c / mining_set["N"]) for p, c in zip(mining_set["vocab"], mining_set["counts"].tolist())]


def rules_to_products(rules: pd.DataFrame, vocab: list) -> pd.DataFrame:
    """Doi chi so san pham trong luat sang product_id; tien de sap tang theo product_id."""
    out = rules.copy()
    out["antecedent"] = [tuple(sorted(vocab[i] for i in x)) for x in rules["antecedent"]]
    out["consequent"] = [vocab[i] for i in rules["consequent"]]
    return out


def fill_popular(recs: list, basket_set: set, popular: list, n: int) -> list:
    """Lap day danh sach bang san pham pho bien chua co trong gio va chua duoc goi y, cong thuc (3.10)."""
    taken = basket_set | {y for y, _, _ in recs}
    for y, pop in popular:
        if len(recs) >= n:
            break
        if y not in taken:
            recs.append((y, pop, "popular"))
    return recs


def rule_value(scoring: str, conf: float, lift: float, count: int) -> float:
    """Dong gop cua mot luat vao diem san pham: w(r) cua (3.7) cho weighted_*, confidence cho noisy-OR (3.9)."""
    if scoring in ("conf", "noisy_or"):
        return conf
    if scoring == "lift":
        return lift
    if scoring == "conf_lift":
        return conf * lift
    return conf * math.log2(1 + lift) * math.log10(1 + count)


class RuleRecommender:
    """Thuat toan 3.1. fill=True la 'Luat + lai', fill=False la 'Luat thuan'."""

    def __init__(self, rules: pd.DataFrame, popular: list, scoring: str = "weighted_max", fill: bool = True):
        self.popular, self.fill, self.mode = popular, fill, SCORING_MODE[scoring]
        self.index = defaultdict(list)                       # chi muc nguoc (3.1): san pham -> luat
        columns = [rules[c].tolist() for c in ("antecedent", "consequent", "support_count", "confidence", "lift")]
        for x, y, count, conf, lift in zip(*columns):
            rule = (tuple(sorted(x)), y, conf, lift, count, rule_value(scoring, conf, lift, count))
            for b in rule[0]:
                self.index[b].append(rule)

    def scores(self, basket) -> dict:
        """Diem cac san pham de xuat boi luat kich hoat R(B) (3.2): {y: (diem, conf, support_count)}, trong do
        conf va support_count lay tu luat dong gop lon nhat (dung de phan xu hoa)."""
        basket_set, acc = set(basket), {}
        for b in sorted(basket_set):
            for x, y, conf, lift, count, value in self.index.get(b, ()):
                # moi luat chi xet mot lan, tu muc nho nhat cua tien de
                if x[0] != b or y in basket_set or lift <= 1 or not all(i in basket_set for i in x):
                    continue
                entry = acc.get(y)
                if entry is None:
                    acc[y] = [1 - value if self.mode == "noisy_or" else value, value, conf, count]
                    continue
                if self.mode == "max":
                    entry[0] = max(entry[0], value)
                elif self.mode == "sum":
                    entry[0] += value
                else:
                    entry[0] *= 1 - value                    # tich (1 - conf) cua noisy-OR
                if (value, conf, count) > (entry[1], entry[2], entry[3]):
                    entry[1:] = [value, conf, count]
        return {y: (1 - e[0] if self.mode == "noisy_or" else e[0], e[2], e[3]) for y, e in acc.items()}

    def rule_hit(self, basket) -> bool:
        return bool(self.scores(basket))

    def recommend(self, basket, n: int) -> list[tuple[int, float, str]]:
        ranked = sorted(self.scores(basket).items(), key=lambda kv: (-kv[1][0], -kv[1][1], -kv[1][2], kv[0]))
        recs = [(y, s[0], "rule") for y, s in ranked[:n]]
        return fill_popular(recs, set(basket), self.popular, n) if self.fill else recs


class TopPopular:
    def __init__(self, popular: list):
        self.popular = popular

    def recommend(self, basket, n: int) -> list:
        return fill_popular([], set(basket), self.popular, n)


class RandomRecommender:
    """N san pham ngau nhien trong V \\ B; mot bo sinh so voi seed co dinh, dung theo thu tu truy van."""

    def __init__(self, vocab: list, seed: int):
        self.vocab, self.rng = np.asarray(vocab), np.random.default_rng(seed)

    def recommend(self, basket, n: int) -> list:
        basket_set = set(basket)
        size = min(len(self.vocab), n + len(basket_set))
        picked = [y for y in self.vocab[self.rng.choice(len(self.vocab), size=size, replace=False)].tolist()
                  if y not in basket_set]
        return [(y, 0.0, "random") for y in picked[:n]]


class ItemKNN:
    """Item-kNN dong xuat hien (3.12): sim theo cosine (2.1) tren du lieu khai pha, moi san pham giu k lang
    gieng gan nhat (hoa thi product_id nho truoc); fill=True lap day bang Top-Popular."""

    def __init__(self, transactions: list[tuple], vocab: list, k: int, popular: list, fill: bool = True):
        self.popular, self.fill = popular, fill
        matrix = transaction_matrix(transactions, len(vocab), dtype=np.float64)
        co = (matrix.T @ matrix).tocsr()                    # so don chua dong thoi hai san pham
        counts, ids = co.diagonal(), np.asarray(vocab)
        self.neighbors = {}
        for i in range(len(vocab)):
            j = co.indices[co.indptr[i]:co.indptr[i + 1]]
            c = co.data[co.indptr[i]:co.indptr[i + 1]]
            keep = j != i
            j, c = j[keep], c[keep]
            if len(j):
                sim = c / np.sqrt(counts[i] * counts[j])
                top = np.lexsort((ids[j], -sim))[:k]
                self.neighbors[vocab[i]] = list(zip(ids[j][top].tolist(), sim[top].tolist()))

    def recommend(self, basket, n: int) -> list:
        basket_set, scores = set(basket), defaultdict(float)
        for b in sorted(basket_set):
            for y, s in self.neighbors.get(b, ()):
                if y not in basket_set:
                    scores[y] += s
        recs = [(y, s, "knn") for y, s in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]
        return fill_popular(recs, basket_set, self.popular, n) if self.fill else recs


# %% [markdown]
# ### Độ đo và kiểm định
# Precision, Recall, HitRate, NDCG tại K theo (2.17)–(2.21), tính từ cùng một danh sách độ dài max(K). Độ bao phủ
# danh mục theo (2.22), RuleHitRate và FallbackRate theo (3.13)–(3.14), ARP theo (4.5), Gini theo (4.6). Khác
# biệt giữa hai phương pháp được kiểm định bằng bootstrap ghép cặp (4.4) với khoảng tin cậy phân vị.

# %%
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


def evaluate(recommender, queries: list, ks) -> pd.DataFrame:
    """Mot dong moi truy van: do do tai tung K, rule_hit (chi voi bo goi y bang luat) va danh sach goi y."""
    n, is_rule, rows = max(ks), isinstance(recommender, RuleRecommender), []
    for q in queries:
        recs = recommender.recommend(q.basket, n)
        items = [y for y, _, _ in recs]
        rows.append({"order_id": q.order_id, "basket_size": len(q.basket), "n_targets": len(q.targets),
                     **query_metrics(items, q.targets, ks),
                     "rule_hit": any(s == "rule" for _, _, s in recs) if is_rule else np.nan,
                     "items": tuple(items)})
    return pd.DataFrame(rows)


def summarize(per_query: pd.DataFrame) -> dict:
    metrics = [c for c in per_query.columns if "@" in c]
    out = {c: float(per_query[c].mean()) for c in metrics}
    hit = per_query["rule_hit"].astype(float)
    out["RuleHitRate"] = float(hit.mean()) if hit.notna().any() else None
    out["FallbackRate"] = 1 - out["RuleHitRate"] if out["RuleHitRate"] is not None else None
    out["n_queries"] = len(per_query)
    return out


def catalog_coverage(per_query: pd.DataFrame, k: int, vocab_size: int) -> float:
    return len({y for items in per_query["items"] for y in items[:k]}) / vocab_size


def arp(per_query: pd.DataFrame, k: int, pop: dict) -> float:
    return float(np.mean([sum(pop.get(y, 0.0) for y in items[:k]) / k for items in per_query["items"]]))


def gini(per_query: pd.DataFrame, k: int, vocab: list) -> float:
    counts = Counter(y for items in per_query["items"] for y in items[:k])
    p = np.sort(np.array([counts.get(y, 0) for y in vocab], dtype=float))
    if p.sum() == 0:
        return float("nan")
    p /= p.sum()
    n = len(p)
    return float(np.sum((2 * np.arange(1, n + 1) - n - 1) * p) / (n - 1))


def paired_bootstrap(a, b, n_resamples: int, ci: float, seed: int) -> dict:
    """Bootstrap ghep cap (4.4): trung binh chenh lech a - b va khoang tin cay phan vi."""
    diff = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    rng = np.random.default_rng(seed)
    means = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(n_resamples)])
    low, high = np.percentile(means, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    return {"mean_diff": float(diff.mean()), "low": float(low), "high": float(high)}


# %% [markdown]
# ### Kiểm chứng bộ gợi ý, độ đo và bootstrap
# Các ca kiểm tra dùng lại ví dụ của báo cáo: Hình 2.9 (độ đo xếp hạng), Bảng 3.7 (xếp hạng lai trên dữ liệu
# ví dụ, N = 3) và ví dụ hai luật ở mục 3.7.1 (ba cách tổng hợp điểm).

# %%
# Hinh 2.9: H = {a, b}, Rec_5 = [c, a, d, e, b] voi a..e = 1..5
m = query_metrics([3, 1, 4, 5, 2], frozenset({1, 2}), [5])
assert m["P@5"] == 0.4 and m["R@5"] == 1.0 and m["HR@5"] == 1.0 and round(m["NDCG@5"], 4) == 0.6241

# Bang 3.7: luat tu du lieu vi du voi min_confidence 0,3; ma san pham trung chi so
BREAD, MILK, EGG, BUTTER = 0, 1, 2, 3
toy_rules = generate_rules(TOY_EXPECTED, n_transactions=6, min_confidence=0.3)
toy_popular = [(i, TOY_EXPECTED[(i,)] / 6) for i in range(4)]
hybrid = RuleRecommender(toy_rules, toy_popular, scoring="weighted_max", fill=True)
recs = hybrid.recommend((BUTTER,), 3)
assert [(y, s) for y, _, s in recs] == [(BREAD, "rule"), (MILK, "popular"), (EGG, "popular")]
assert abs(recs[0][1] - 0.5427) < 1e-4
recs = hybrid.recommend((BREAD, MILK), 3)
assert [(y, s) for y, _, s in recs] == [(BUTTER, "rule"), (EGG, "popular")] and abs(recs[0][1] - 0.2171) < 1e-4
assert [(y, s) for y, _, s in hybrid.recommend((MILK,), 3)] == [(BREAD, "popular"), (EGG, "popular"),
                                                               (BUTTER, "popular")]
assert hybrid.rule_hit((BUTTER,)) and not hybrid.rule_hit((MILK,))
assert [(y, s) for y, _, s in hybrid.recommend((), 2)] == [(BREAD, "popular"), (MILK, "popular")]
pure = RuleRecommender(toy_rules, toy_popular, scoring="weighted_max", fill=False)
assert [(y, s) for y, _, s in pure.recommend((BUTTER,), 3)] == [(BREAD, "rule")] and pure.recommend((MILK,), 3) == []
for size in range(5):                     # khong goi y san pham da co trong gio, khong trung, du N khi con hang
    for basket in combinations(range(4), size):
        for n in (1, 2, 3, 4):
            items = [y for y, _, _ in hybrid.recommend(basket, n)]
            assert not set(items) & set(basket) and len(items) == len(set(items)) == min(n, 4 - size)

# Muc 3.7.1: hai luat cung de xuat Y (conf 0,5, lift 2,0, sigma 120 va conf 0,4, lift 1,5, sigma 300)
X1, X2, Y = 10, 11, 12
two_rules = pd.DataFrame([((X1,), Y, 120, 0.0, 0.5, 2.0), ((X2,), Y, 300, 0.0, 0.4, 1.5)], columns=RULE_COLUMNS)
expected = {"conf": 0.5, "lift": 2.0, "conf_lift": 1.0, "weighted_max": 1.6506, "weighted_sum": 2.9612,
            "noisy_or": 0.7}
for scoring, value in expected.items():
    (item, score, source), = RuleRecommender(two_rules, [], scoring=scoring, fill=False).recommend((X1, X2), 5)
    assert item == Y and source == "rule" and abs(score - value) < 1e-4, (scoring, score)
pair_rule = pd.DataFrame([((X1, X2), Y, 120, 0.0, 0.5, 2.0)], columns=RULE_COLUMNS)
(_, score, _), = RuleRecommender(pair_rule, [], "weighted_sum", fill=False).recommend((X1, X2), 5)
assert abs(score - 1.6506) < 1e-4                    # luat hai tien de chi tinh mot lan
assert RuleRecommender(pair_rule, [], "weighted_max", fill=False).recommend((X1,), 5) == []   # X khong nam tron trong B

# Phan xu hoa: confidence giam, support_count giam, product_id tang
A = 30
tie_rules = pd.DataFrame([((A,), 24, 50, 0.0, 0.3, 2.0), ((A,), 23, 50, 0.0, 0.6, 2.0),
                          ((A,), 22, 80, 0.0, 0.6, 2.0), ((A,), 21, 50, 0.0, 0.6, 2.0)], columns=RULE_COLUMNS)
assert [y for y, _, _ in RuleRecommender(tie_rules, [], "lift", fill=False).recommend((A,), 4)] == [22, 21, 23, 24]

# Doi chung: Top-Popular, Random, Item-kNN
assert [y for y, _, _ in TopPopular(toy_popular).recommend((BREAD,), 2)] == [MILK, EGG]
picked = [y for y, _, _ in RandomRecommender(list(range(100)), seed=7).recommend(tuple(range(10)), 20)]
assert len(set(picked)) == 20 and not set(picked) & set(range(10))
knn_popular = [(100, 0.6), (200, 0.6), (300, 0.4), (400, 0.2)]
knn = ItemKNN([(0, 1), (0, 1), (0, 2), (1, 2), (3,)], [100, 200, 300, 400], k=1, popular=knn_popular)
recs = knn.recommend((100,), 3)
assert [(y, s) for y, _, s in recs] == [(200, "knn"), (300, "popular"), (400, "popular")]
assert abs(recs[0][1] - 2 / 3) < 1e-12               # cosine (2.1): 2 / sqrt(3 * 3)
assert [y for y, _, _ in knn.recommend((300,), 2)] == [100, 200]   # hoa sim: product_id nho truoc
assert [y for y, _, _ in knn.recommend((100, 200), 4)] == [300, 400]

# Truy van danh gia (3.4) va ty le OOV (3.5)
toy_tx = {5: tuple(range(1, 12)), 3: (1, 99), 4: (2, 3), 7: (4,)}
queries = make_queries(toy_tx, list(range(1, 12)), target_ratio=0.2, min_basket=2, seed=43)
assert [q.order_id for q in queries] == [4, 5]       # don 3 chi con 1 san pham trong V, don 7 qua ngan
assert [len(q.targets) for q in queries] == [1, 2]   # max(1, floor(0,2 * |T'|))
q5 = queries[1]
assert set(q5.basket) | q5.targets == set(range(1, 12)) and not set(q5.basket) & q5.targets
assert queries == make_queries(toy_tx, list(range(1, 12)), 0.2, 2, 43)
assert abs(oov_rate(toy_tx, list(range(1, 12))) - 1 / 16) < 1e-12

# evaluate, summarize, coverage, ARP, Gini
per_query = evaluate(hybrid, [Query(1, (BUTTER,), frozenset({BREAD})), Query(2, (MILK,), frozenset({BUTTER}))], [1, 3])
assert list(per_query["HR@1"]) == [1.0, 0.0] and list(per_query["HR@3"]) == [1.0, 1.0]
assert list(per_query["rule_hit"]) == [True, False]
summary = summarize(per_query)
assert summary["HR@1"] == 0.5 and summary["RuleHitRate"] == 0.5 and summary["FallbackRate"] == 0.5
assert summary["n_queries"] == 2
items = pd.DataFrame({"items": [(1, 2), (1, 3)]})
assert catalog_coverage(items, 2, vocab_size=4) == 0.75
assert abs(arp(items, 2, {1: 0.5, 2: 0.2, 3: 0.1}) - ((0.5 + 0.2) / 2 + (0.5 + 0.1) / 2) / 2) < 1e-12
assert abs(gini(pd.DataFrame({"items": [(1,), (2,), (3,), (4,)]}), 1, [1, 2, 3, 4])) < 1e-12   # deu nhau
assert abs(gini(pd.DataFrame({"items": [(4,), (4,)]}), 1, [1, 2, 3, 4]) - 1) < 1e-12           # don ve mot san pham

# Bootstrap ghep cap (4.4)
same = np.linspace(0, 1, 50)
boot = paired_bootstrap(same, same, n_resamples=200, ci=0.95, seed=1)
assert boot["mean_diff"] == 0 and boot["low"] == 0 and boot["high"] == 0
shifted = paired_bootstrap(same + 0.25, same, n_resamples=200, ci=0.95, seed=1)
assert all(abs(shifted[key] - 0.25) < 1e-9 for key in ("mean_diff", "low", "high"))
print("Kiểm chứng bộ gợi ý, độ đo và bootstrap: đạt")

# %% [markdown]
# ## 5. Chọn tham số và so sánh phương pháp: E3, E4, E5 (mục 4.4.3, 4.5)
#
# ### Giai đoạn chọn tham số trên tập kiểm định
# Vocabulary, độ phổ biến, luật và độ tương đồng Item-kNN chỉ tính trên 70.000 đơn train; chất lượng đo trên các
# truy vấn của 10.000 đơn validation. E3 quét lưới min_support × min_confidence với "Luật + lai" và hàm điểm mặc
# định (3.7). Khai phá dùng `selection_algorithm` của config (ba thuật toán cho cùng tập mục, xem E1).

# %%
def assert_fitted_on(mining_set: dict, transactions: dict, forbidden_ids) -> None:
    """Vocabulary va do pho bien chi tinh tu giao dich duoc phep, khong chua don nao cua tap danh gia."""
    assert not set(transactions) & set(np.asarray(forbidden_ids).tolist()), "Dữ liệu khai phá chứa đơn đánh giá"
    assert mining_set["N"] == len(transactions)
    assert mining_set["vocab"] == build_vocab(transactions, len(mining_set["vocab"])), "Vocabulary không khớp"


REC, HOLDOUT = CFG["recommend"], CFG["holdout"]
KS, SEL_METRIC = REC["k_values"], REC["selection_metric"].upper()
SEL_K = int(SEL_METRIC.split("@")[1])
MINE = ALGORITHMS[CFG["mining"]["selection_algorithm"]]
SUPPORTS, CONFIDENCES = CFG["mining"]["min_support_grid"], CFG["mining"]["min_confidence_grid"]
SCORING_LABEL = {"conf": "conf", "lift": "lift", "conf_lift": "conf × lift", "weighted_max": "max w(r)",
                 "weighted_sum": "Σ w(r)", "noisy_or": "noisy-OR"}
SCORING_REF = {"weighted_max": " (@eq:score-max)", "weighted_sum": " (@eq:score-sum)",
               "noisy_or": " (@eq:score-noisy-or)"}

TRAIN = prepare_mining_set(TX["train"], CFG["vocab"]["size"])
assert_fitted_on(TRAIN, TX["train"], np.concatenate([SPLITS["valid"], SPLITS["test"]]))
assert_fitted_on(DEV, TX["dev"], SPLITS["test"])
POPULAR_TRAIN = popular_items(TRAIN)
VALID_QUERIES = make_queries(TX["valid"], TRAIN["vocab"], HOLDOUT["target_ratio"], HOLDOUT["min_basket"],
                             CFG["seeds"]["holdout"])
print(f"Train: N = {TRAIN['N']}; truy vấn validation: {len(VALID_QUERIES)}")

# %%
e3_rows, TRAIN_ITEMSETS = [], {}
for support in SUPPORTS:
    TRAIN_ITEMSETS[support] = MINE(TRAIN["encoded"], len(TRAIN["vocab"]), support_to_count(support, TRAIN["N"]),
                                   CFG["mining"]["max_len"])
    for confidence in CONFIDENCES:
        rules = rules_to_products(generate_rules(TRAIN_ITEMSETS[support], TRAIN["N"], confidence), TRAIN["vocab"])
        per_query = evaluate(RuleRecommender(rules, POPULAR_TRAIN, REC["default_scoring"]), VALID_QUERIES, KS)
        e3_rows.append({"min_support": support, "min_confidence": confidence, "n_rules": len(rules),
                        "coverage": catalog_coverage(per_query, SEL_K, len(TRAIN["vocab"])), **summarize(per_query)})
    print(f"support {fmt_support(support)}: {len(TRAIN_ITEMSETS[support])} tập mục, "
          f"{e3_rows[-len(CONFIDENCES)]['n_rules']} luật ở confidence thấp nhất")
E3 = pd.DataFrame(e3_rows)
save_csv(E3, "e3_grid")
# Chon theo NDCG@10; hoa thi uu tien nguong cao hon (it luat hon)
BEST_E3 = E3.sort_values([SEL_METRIC, "min_support", "min_confidence"], ascending=False).iloc[0]
show(E3[["min_support", "min_confidence", "n_rules", "RuleHitRate", "coverage", SEL_METRIC]])

# %%
# Bang E3: chi so chon tham so theo nguong; o tot nhat in dam
grid_table = []
for support in SUPPORTS:
    row = {"min_support": fmt_support(support)}
    for confidence in CONFIDENCES:
        cell = E3[(E3["min_support"] == support) & (E3["min_confidence"] == confidence)].iloc[0]
        text = fmt_vi(cell[SEL_METRIC], 4)
        is_best = (support, confidence) == (BEST_E3["min_support"], BEST_E3["min_confidence"])
        row[f"conf = {fmt_support(confidence)}"] = f"**{text}**" if is_best else text
    grid_table.append(row)
write_md_table(pd.DataFrame(grid_table), "e3_grid",
               f"{SEL_METRIC} của Luật + lai trên tập kiểm định theo min_support (hàng) và min_confidence (cột); "
               "giá trị lớn nhất in đậm", widths=[2.9] + [2.6] * len(CONFIDENCES), font=11)

# Bang day du cho Phu luc B
# Nhan cot ngan de chin cot vua be rong trang; cac do do tinh tai K = SEL_K
full_grid = [{"min_sup": fmt_support(r["min_support"]) if i % len(CONFIDENCES) == 0 else "",
              "min_conf": fmt_support(r["min_confidence"]), "Số luật": fmt_vi(r["n_rules"], 0),
              "Rule-HitRate": fmt_vi(r["RuleHitRate"], 1, True), "Coverage": fmt_vi(r["coverage"], 1, True),
              **{f"{short}@{SEL_K}": fmt_vi(r[f"{short}@{SEL_K}"], 4) for short in ("P", "R", "HR", "NDCG")}}
             for i, r in enumerate(E3.to_dict("records"))]
write_md_table(pd.DataFrame(full_grid), "e3_grid_full",
               f"Kết quả đầy đủ của lưới ngưỡng E3 trên tập kiểm định (Luật + lai, hàm điểm mặc định; các độ đo tại "
               f"K = {SEL_K})", widths=[1.9, 1.9, 1.4, 1.9, 2.0, 1.5, 1.5, 1.7, 2.2], font=10)

# %% [markdown]
# ### Hình 4.8: số luật, RuleHitRate, coverage và NDCG@10 theo ngưỡng

# %%
from matplotlib.colors import LinearSegmentedColormap, LogNorm  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

SEQ_CMAP = LinearSegmentedColormap.from_list("basketrec_blue", ["#f3f7fc"] + BLUE_RAMP)


def heatmap_panel(ax, values: np.ndarray, title: str, fmt, log: bool = False, mark=None) -> None:
    """Ban do nhiet mot chi so tren luoi nguong; chu sang hay toi theo do sang cua o."""
    colors, norm = values, None
    if log:                                 # o bang 0 to mau nhat cua thang log, van ghi so 0
        floor = max(values.min(), 1)
        colors = np.maximum(values, floor)
        norm = LogNorm(vmin=floor, vmax=max(values.max(), floor + 1))
    image = ax.imshow(colors, cmap=SEQ_CMAP, norm=norm, aspect="auto")
    for (i, j), value in np.ndenumerate(values):
        r, g, b, _ = image.cmap(image.norm(colors[i, j]))
        dark = 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.5
        ax.text(j, i, fmt(value), ha="center", va="center", fontsize=8, color="white" if dark else INK)
    if mark is not None:
        ax.add_patch(Rectangle((mark[1] - 0.5, mark[0] - 0.5), 1, 1, fill=False, ec=SERIES[1], lw=2))
    ax.set_title(title)
    ax.set_xticks(range(len(CONFIDENCES)), [fmt_support(c) for c in CONFIDENCES])
    ax.set_yticks(range(len(SUPPORTS)), [fmt_support(s) for s in SUPPORTS])
    ax.set_xlabel("min_confidence")
    ax.set_ylabel("min_support")
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)


def grid_values(column: str) -> np.ndarray:
    return E3.pivot(index="min_support", columns="min_confidence", values=column).loc[SUPPORTS, CONFIDENCES] \
        .to_numpy(dtype=float)


best_cell = (SUPPORTS.index(BEST_E3["min_support"]), CONFIDENCES.index(BEST_E3["min_confidence"]))
fig, axes = plt.subplots(2, 2, figsize=(7.4, 6.8))
heatmap_panel(axes[0, 0], grid_values("n_rules"), "Số luật (thang màu log)", lambda v: fmt_vi(v, 0), log=True)
heatmap_panel(axes[0, 1], grid_values("RuleHitRate"), "RuleHitRate", lambda v: fmt_vi(v, 0, True))
heatmap_panel(axes[1, 0], grid_values("coverage"), f"Coverage@{SEL_K}", lambda v: fmt_vi(v, 1, True))
heatmap_panel(axes[1, 1], grid_values(SEL_METRIC), SEL_METRIC, lambda v: fmt_vi(v, 4), mark=best_cell)
fig.tight_layout()
save_fig(fig, "fig4_8_threshold_heatmaps")

# %% [markdown]
# ### Chọn hàm điểm và k của Item-kNN
# Tại ngưỡng đã chọn, sáu hàm điểm của E5 được so sánh trên tập kiểm định; Item-kNN chọn k ∈ {20; 50; 100} theo
# cùng tiêu chí. Hòa thì ưu tiên hàm điểm mặc định và k nhỏ hơn.

# %%
SELECTED = {"min_support": float(BEST_E3["min_support"]), "min_confidence": float(BEST_E3["min_confidence"])}
selected_rules = rules_to_products(generate_rules(TRAIN_ITEMSETS[SELECTED["min_support"]], TRAIN["N"],
                                                  SELECTED["min_confidence"]), TRAIN["vocab"])
VALID_SCORING = {scoring: summarize(evaluate(RuleRecommender(selected_rules, POPULAR_TRAIN, scoring),
                                             VALID_QUERIES, KS)) for scoring in REC["scoring_variants"]}
SELECTED["scoring"] = max(REC["scoring_variants"],
                          key=lambda s: (VALID_SCORING[s][SEL_METRIC], s == REC["default_scoring"]))
VALID_KNN = {k: summarize(evaluate(ItemKNN(TRAIN["encoded"], TRAIN["vocab"], k, POPULAR_TRAIN), VALID_QUERIES, KS))
             for k in REC["knn_neighbors"]}
SELECTED["knn_k"] = max(REC["knn_neighbors"], key=lambda k: (VALID_KNN[k][SEL_METRIC], -k))
VALID_TOP = summarize(evaluate(TopPopular(POPULAR_TRAIN), VALID_QUERIES, KS))
save_json({"selected": SELECTED, "selection_metric": SEL_METRIC, "n_valid_queries": len(VALID_QUERIES),
           "n_rules": len(selected_rules), "valid_scoring": VALID_SCORING,
           "valid_knn": {str(k): v for k, v in VALID_KNN.items()}, "valid_top_popular": VALID_TOP}, "selection")

selection_table = pd.DataFrame([
    {"Tham số": "min_support", "Giá trị khảo sát": f"{len(SUPPORTS)} mức, {fmt_support(min(SUPPORTS))}–"
                                                   f"{fmt_support(max(SUPPORTS))}",
     "Giá trị chọn": fmt_support(SELECTED["min_support"]), SEL_METRIC: fmt_vi(BEST_E3[SEL_METRIC], 4)},
    {"Tham số": "min_confidence", "Giá trị khảo sát": f"{len(CONFIDENCES)} mức, {fmt_support(min(CONFIDENCES))}–"
                                                      f"{fmt_support(max(CONFIDENCES))}",
     "Giá trị chọn": fmt_support(SELECTED["min_confidence"]), SEL_METRIC: fmt_vi(BEST_E3[SEL_METRIC], 4)},
    {"Tham số": "Hàm điểm", "Giá trị khảo sát": f"{len(REC['scoring_variants'])} biến thể (E5)",
     "Giá trị chọn": SCORING_LABEL[SELECTED["scoring"]] + SCORING_REF.get(SELECTED["scoring"], ""),
     SEL_METRIC: fmt_vi(VALID_SCORING[SELECTED["scoring"]][SEL_METRIC], 4)},
    {"Tham số": "k của Item-kNN", "Giá trị khảo sát": "; ".join(str(k) for k in REC["knn_neighbors"]),
     "Giá trị chọn": str(SELECTED["knn_k"]), SEL_METRIC: fmt_vi(VALID_KNN[SELECTED["knn_k"]][SEL_METRIC], 4)},
])
write_md_table(selection_table, "selection",
               f"Tham số được chọn theo {SEL_METRIC} trên {fmt_vi(len(VALID_QUERIES), 0)} truy vấn của tập kiểm "
               f"định (Top-Popular đạt {fmt_vi(VALID_TOP[SEL_METRIC], 4)})", widths=[3.6, 4.6, 4.2, 3.6], font=11.5)
print("Tham số chọn:", SELECTED)

# %% [markdown]
# ### Mô hình cuối và E4 trên tập kiểm thử (mục 4.5.1)
# Với tham số đã chọn, luật được khai phá lại trên 80.000 đơn train + validation; vocabulary, độ phổ biến và
# Item-kNN cũng tính lại trên tập này. Mỗi phương pháp được đánh giá đúng một lần trên các truy vấn của tập kiểm
# thử; điểm từng truy vấn được lưu để kiểm định ghép cặp.

# %%
FINAL_ITEMSETS = MINE(DEV["encoded"], len(DEV["vocab"]), support_to_count(SELECTED["min_support"], DEV["N"]),
                      CFG["mining"]["max_len"])
FINAL_RULES = rules_to_products(generate_rules(FINAL_ITEMSETS, DEV["N"], SELECTED["min_confidence"]), DEV["vocab"])
POPULAR_DEV = popular_items(DEV)
POP_DEV = dict(POPULAR_DEV)
TEST_QUERIES = make_queries(TX["test"], DEV["vocab"], HOLDOUT["target_ratio"], HOLDOUT["min_basket"],
                            CFG["seeds"]["holdout"])
METHODS = {
    "Random": RandomRecommender(DEV["vocab"], CFG["seeds"]["random_baseline"]),
    "Top-Popular": TopPopular(POPULAR_DEV),
    "Item-kNN": ItemKNN(DEV["encoded"], DEV["vocab"], SELECTED["knn_k"], POPULAR_DEV),
    "Luật thuần": RuleRecommender(FINAL_RULES, POPULAR_DEV, SELECTED["scoring"], fill=False),
    "Luật + lai": RuleRecommender(FINAL_RULES, POPULAR_DEV, SELECTED["scoring"], fill=True),
}
PER_QUERY_TEST = {name: evaluate(rec, TEST_QUERIES, KS) for name, rec in METHODS.items()}
assert all(list(pq["order_id"]) == [q.order_id for q in TEST_QUERIES] for pq in PER_QUERY_TEST.values())
pd.concat([pq.assign(method=name, items=pq["items"].map(list)) for name, pq in PER_QUERY_TEST.items()]) \
    .to_parquet(PATHS["results_dir"] / "per_query_test.parquet", index=False)

e4_rows = []
for name, pq in PER_QUERY_TEST.items():
    s = summarize(pq)
    for k in KS:
        e4_rows.append({"method": name, "K": k, "precision": s[f"P@{k}"], "recall": s[f"R@{k}"],
                        "hitrate": s[f"HR@{k}"], "ndcg": s[f"NDCG@{k}"],
                        "coverage": catalog_coverage(pq, k, len(DEV["vocab"])), "rule_hit_rate": s["RuleHitRate"]})
E4 = pd.DataFrame(e4_rows)
save_csv(E4, "e4_methods")
RULE_HIT_TEST = PER_QUERY_TEST["Luật + lai"]["rule_hit"].astype(bool).to_numpy()
print(f"Truy vấn test: {len(TEST_QUERIES)}; luật: {len(FINAL_RULES)}; RuleHitRate: {RULE_HIT_TEST.mean():.4f}; "
      f"OOV: {oov_rate(TX['test'], DEV['vocab']):.4f}")
show(E4)

# %%
# Bang E4: moi khoi la mot gia tri K; gia tri tot nhat cua tung do do trong khoi in dam
METRIC_LABEL = {"precision": "Precision", "recall": "Recall", "hitrate": "HitRate", "ndcg": "NDCG",
                "coverage": "Coverage"}


def bold_best(values: list, texts: list) -> list:
    best = max(values)
    return [f"**{t}**" if v == best else t for v, t in zip(values, texts)]


e4_table = []
for k in KS:
    block = E4[E4["K"] == k]
    columns = {}
    for metric, label in METRIC_LABEL.items():
        values = block[metric].tolist()
        texts = [fmt_vi(v, 1, True) if metric == "coverage" else fmt_vi(v, 4) for v in values]
        columns[label] = bold_best(values, texts)
    for i, name in enumerate(block["method"]):
        e4_table.append({"K": str(k) if i == 0 else "", "Phương pháp": name,
                         **{label: columns[label][i] for label in METRIC_LABEL.values()}})
write_md_table(pd.DataFrame(e4_table), "e4_methods",
               f"Chất lượng gợi ý trên {fmt_vi(len(TEST_QUERIES), 0)} truy vấn của tập kiểm thử (giá trị tốt nhất "
               "của mỗi độ đo tại từng K in đậm)", widths=[1.1, 3.0, 2.4, 2.4, 2.4, 2.4, 2.3], font=11)

subset = RULE_HIT_TEST
subset_table = []
for name, pq in PER_QUERY_TEST.items():
    part = pq[subset]
    subset_table.append({"Phương pháp": name, **{f"{label}@{SEL_K}": part[f"{short}@{SEL_K}"].mean()
                                                 for short, label in (("P", "Precision"), ("R", "Recall"),
                                                                      ("HR", "HitRate"), ("NDCG", "NDCG"))}})
subset_frame = pd.DataFrame(subset_table)
for column in subset_frame.columns[1:]:
    subset_frame[column] = bold_best(subset_frame[column].tolist(), [fmt_vi(v, 4) for v in subset_frame[column]])
write_md_table(subset_frame, "e4_rule_subset",
               f"Chất lượng gợi ý trên tập con {fmt_vi(int(subset.sum()), 0)} truy vấn có luật được kích hoạt "
               f"({fmt_vi(subset.mean(), 1, True)} số truy vấn của tập kiểm thử)", widths=[4.0, 3.0, 3.0, 3.0, 3.0],
               font=11.5)

# %%
# Bootstrap ghep cap (4.4) va do thay doi tuong doi (4.2) tai K chon tham so
PAIRS = [("Luật + lai", "Top-Popular"), ("Luật + lai", "Item-kNN"), ("Luật thuần", "Top-Popular")]
boot_rows = []
for model, base in PAIRS:
    for short, label in (("P", "Precision"), ("R", "Recall"), ("HR", "HitRate"), ("NDCG", "NDCG")):
        column = f"{short}@{SEL_K}"
        a, b = PER_QUERY_TEST[model][column].to_numpy(), PER_QUERY_TEST[base][column].to_numpy()
        boot = paired_bootstrap(a, b, CFG["bootstrap"]["n_resamples"], CFG["bootstrap"]["ci"],
                                CFG["seeds"]["split"])
        boot_rows.append({"model": model, "base": base, "metric": column, "mean_model": a.mean(),
                          "mean_base": b.mean(), **boot, "relative_change": ratio(a.mean() - b.mean(), b.mean())})
E4_BOOT = pd.DataFrame(boot_rows)
save_csv(E4_BOOT, "e4_bootstrap")
boot_table = pd.DataFrame([{
    "So sánh": f"{r.model} so với {r.base}" if i % 4 == 0 else "", "Độ đo": r.metric,
    "Chênh lệch trung bình": fmt_vi(r.mean_diff, 4),
    "KTC 95%": f"[{fmt_vi(r.low, 4)}; {fmt_vi(r.high, 4)}]",
    "Δ%": fmt_vi(r.relative_change, 1, True) if r.relative_change is not None else "–",
    "Có ý nghĩa": "Có" if r.low > 0 or r.high < 0 else "Không",
} for i, r in enumerate(E4_BOOT.itertuples())])
write_md_table(boot_table, "e4_bootstrap",
               f"Bootstrap ghép cặp ({fmt_vi(CFG['bootstrap']['n_resamples'], 0)} lần lấy mẫu lại) cho các khác biệt "
               "trên tập kiểm thử; Δ% theo @eq:relative-change", widths=[4.0, 2.6, 2.4, 3.6, 1.8, 1.6], font=11)
show(boot_table)

# %% [markdown]
# ### Hình 4.11: chất lượng gợi ý của các phương pháp

# %%
fig, axes = plt.subplots(2, 2, figsize=(7.4, 6.0), sharex=True)
names = list(METHODS)
width = 0.8 / len(names)
for ax, metric in zip(axes.flat, ("precision", "recall", "hitrate", "ndcg")):
    for idx, name in enumerate(names):
        part = E4[E4["method"] == name].sort_values("K")
        x = np.arange(len(KS)) + (idx - (len(names) - 1) / 2) * width
        ax.bar(x, part[metric], width=width * 0.9, color=SERIES[idx], label=name)
    ax.set_title(f"{METRIC_LABEL[metric]}@K")
    ax.set_xticks(range(len(KS)), [f"K = {k}" for k in KS])
    ax.yaxis.set_major_formatter(ViTickFormatter())
    ax.grid(axis="x", visible=False)
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=len(names), bbox_to_anchor=(0.5, 1.02))
fig.tight_layout(rect=(0, 0, 1, 0.95))
save_fig(fig, "fig4_11_method_comparison")

# %% [markdown]
# ### E5 – Ablation hàm điểm (mục 4.5.2)
# Sáu hàm điểm dùng cùng tập luật: trên tập kiểm định với luật khai phá từ train (đã tính khi chọn tham số) và trên
# tập kiểm thử với luật của mô hình cuối.

# %%
TEST_SCORING = {scoring: summarize(evaluate(RuleRecommender(FINAL_RULES, POPULAR_DEV, scoring), TEST_QUERIES, KS))
                for scoring in REC["scoring_variants"]}
E5 = pd.DataFrame([{"scoring": s, **{f"valid_{m}": VALID_SCORING[s][m] for m in (SEL_METRIC, f"HR@{SEL_K}")},
                    **{f"test_{m}": TEST_SCORING[s][m] for m in (SEL_METRIC, f"HR@{SEL_K}")}}
                   for s in REC["scoring_variants"]])
save_csv(E5, "e5_scoring")
e5_table = pd.DataFrame({"Hàm điểm": [SCORING_LABEL[s] + SCORING_REF.get(s, "") for s in E5["scoring"]]})
for column, label in ((f"valid_{SEL_METRIC}", f"{SEL_METRIC} kiểm định"), (f"valid_HR@{SEL_K}", f"HitRate@{SEL_K} kiểm định"),
                      (f"test_{SEL_METRIC}", f"{SEL_METRIC} kiểm thử"), (f"test_HR@{SEL_K}", f"HitRate@{SEL_K} kiểm thử")):
    e5_table[label] = bold_best(E5[column].tolist(), [fmt_vi(v, 4) for v in E5[column]])
write_md_table(e5_table, "e5_scoring", "So sánh sáu hàm điểm trên cùng tập luật (giá trị tốt nhất mỗi cột in đậm)",
               widths=[3.6, 3.1, 3.1, 3.1, 3.1], font=11)

fig, ax = plt.subplots(figsize=(7.2, 3.9))
y = np.arange(len(E5))
for idx, (column, label) in enumerate(((f"valid_{SEL_METRIC}", "Tập kiểm định"), (f"test_{SEL_METRIC}", "Tập kiểm thử"))):
    values = E5[column].to_numpy()
    ax.barh(y + (idx - 0.5) * 0.38, values, height=0.34, color=SERIES[idx], label=label)
    for yy, v in zip(y + (idx - 0.5) * 0.38, values):
        ax.text(v, yy, " " + fmt_vi(v, 4), va="center", fontsize=9, color=INK2)
ax.set_yticks(y, [SCORING_LABEL[s] for s in E5["scoring"]])
ax.invert_yaxis()
ax.set_xlabel(SEL_METRIC)
ax.set_xlim(0, E5[[f"valid_{SEL_METRIC}", f"test_{SEL_METRIC}"]].to_numpy().max() * 1.2)
ax.xaxis.set_major_formatter(ViTickFormatter())
ax.grid(axis="y", visible=False)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
save_fig(fig, "fig4_13_scoring_ablation")

# %%
# So lieu cho bao cao (muc 4.4.3, 4.5); khoa chi gom chu khong dau, so, dau gach de dung trong {{val: ...}};
# hau to _en la dinh dang tieng Anh cho phan Abstract
METHOD_KEY = {"Random": "random", "Top-Popular": "toppop", "Item-kNN": "knn", "Luật thuần": "pure",
              "Luật + lai": "hybrid"}


def fmt_support_en(value: float) -> str:
    return np.format_float_positional(value, trim="-")


e4_k = E4[E4["K"] == SEL_K].set_index("method")
SUMMARY["sel"] = {"min_support": fmt_support(SELECTED["min_support"]),
                  "min_support_en": fmt_support_en(SELECTED["min_support"]),
                  "min_confidence": fmt_support(SELECTED["min_confidence"]),
                  "min_confidence_en": fmt_support_en(SELECTED["min_confidence"]),
                  "scoring": SCORING_LABEL[SELECTED["scoring"]], "knn_k": str(SELECTED["knn_k"]),
                  "valid_metric": fmt_vi(BEST_E3[SEL_METRIC], 4), "n_valid_queries": fmt_vi(len(VALID_QUERIES), 0),
                  "n_rules_train": fmt_vi(len(selected_rules), 0), "valid_toppop": fmt_vi(VALID_TOP[SEL_METRIC], 4)}
SUMMARY["e4"] = {"k": str(SEL_K), "n_test_queries": fmt_vi(len(TEST_QUERIES), 0), "n_rules": fmt_vi(len(FINAL_RULES), 0),
                 "rule_hit_rate": fmt_vi(RULE_HIT_TEST.mean(), 1, True),
                 "fallback_rate": fmt_vi(1 - RULE_HIT_TEST.mean(), 1, True),
                 "oov_rate": fmt_vi(oov_rate(TX["test"], DEV["vocab"]), 1, True)}
for name in METHODS:
    values = {"precision": "p", "recall": "r", "hitrate": "hr", "ndcg": "ndcg"}
    SUMMARY["e4"][METHOD_KEY[name]] = {
        **{f"{short}{SEL_K}": fmt_vi(e4_k.at[name, metric], 4) for metric, short in values.items()},
        **{f"{short}{SEL_K}_en": fmt_en(e4_k.at[name, metric], 4) for metric, short in values.items()},
        "coverage": fmt_vi(e4_k.at[name, "coverage"], 1, True)}
main_test = E4_BOOT[(E4_BOOT["model"] == "Luật + lai") & (E4_BOOT["base"] == "Top-Popular")
                    & (E4_BOOT["metric"] == SEL_METRIC)].iloc[0]
significant = main_test["low"] > 0 or main_test["high"] < 0
SUMMARY["e4"]["significance_text"] = (
    f"chênh lệch {SEL_METRIC} là {fmt_vi(main_test['mean_diff'], 4)} với khoảng tin cậy 95% "
    f"[{fmt_vi(main_test['low'], 4)}; {fmt_vi(main_test['high'], 4)}], "
    + ("có ý nghĩa thống kê." if significant else "chưa có ý nghĩa thống kê."))
SUMMARY["e4"]["significance_text_en"] = (
    f"the {SEL_METRIC} difference is {fmt_en(main_test['mean_diff'], 4)} with a 95% confidence interval of "
    f"[{fmt_en(main_test['low'], 4)}, {fmt_en(main_test['high'], 4)}], which is "
    + ("statistically significant." if significant else "not statistically significant."))
SUMMARY["e4_bootstrap"] = {}
for r in E4_BOOT.itertuples():
    pair = SUMMARY["e4_bootstrap"].setdefault(f"{METHOD_KEY[r.model]}_vs_{METHOD_KEY[r.base]}", {})
    pair[r.metric.split("@")[0].lower()] = {
        "diff": fmt_vi(r.mean_diff, 4), "low": fmt_vi(r.low, 4), "high": fmt_vi(r.high, 4),
        "relative": fmt_vi(r.relative_change, 1, True), "significant": bool(r.low > 0 or r.high < 0)}
SUMMARY["e5"] = {s: {"valid": fmt_vi(VALID_SCORING[s][SEL_METRIC], 4), "test": fmt_vi(TEST_SCORING[s][SEL_METRIC], 4)}
                 for s in REC["scoring_variants"]}
show(pd.DataFrame({k: v for k, v in SUMMARY["e4"].items() if isinstance(v, dict)}))

# %% [markdown]
# ## 6. Độ nhạy, độ ổn định, phân tích lỗi và trực quan luật: E6, E7, E8 (mục 4.6–4.8)
#
# ### E6 – Độ nhạy theo kích thước vocabulary và max_len (tập kiểm định)
# Giữ ngưỡng và hàm điểm đã chọn, thay đổi M và max_len. Vì T′ = T ∩ V phụ thuộc V nên tập truy vấn thay đổi theo
# M; Top-Popular được đánh giá trên cùng tập truy vấn của từng M để so sánh.

# %%
SENS = CFG["sensitivity"]
e6_rows = []
for vocab_size in SENS["vocab_sizes"]:
    mining_set = prepare_mining_set(TX["train"], vocab_size)
    popular = popular_items(mining_set)
    queries = make_queries(TX["valid"], mining_set["vocab"], HOLDOUT["target_ratio"], HOLDOUT["min_basket"],
                           CFG["seeds"]["holdout"])
    top = summarize(evaluate(TopPopular(popular), queries, KS))
    for max_len in SENS["max_len"]:
        itemsets = MINE(mining_set["encoded"], len(mining_set["vocab"]),
                        support_to_count(SELECTED["min_support"], mining_set["N"]), max_len)
        rules = rules_to_products(generate_rules(itemsets, mining_set["N"], SELECTED["min_confidence"]),
                                  mining_set["vocab"])
        per_query = evaluate(RuleRecommender(rules, popular, SELECTED["scoring"]), queries, KS)
        s = summarize(per_query)
        e6_rows.append({"vocab_size": vocab_size, "max_len": max_len, "n_rules": len(rules),
                        "n_queries": len(queries), "oov_rate": oov_rate(TX["valid"], mining_set["vocab"]),
                        "coverage": catalog_coverage(per_query, SEL_K, len(mining_set["vocab"])),
                        "rule_hit_rate": s["RuleHitRate"], "ndcg": s[SEL_METRIC], "hitrate": s[f"HR@{SEL_K}"],
                        "ndcg_top_popular": top[SEL_METRIC]})
E6 = pd.DataFrame(e6_rows)
save_csv(E6, "e6_sensitivity")
# Cau hinh mac dinh (M = 5.000, max_len = 3) phai cho dung ket qua cua buoc chon ham diem
default = E6[(E6["vocab_size"] == CFG["vocab"]["size"]) & (E6["max_len"] == CFG["mining"]["max_len"])]
if len(default):
    assert abs(default["ndcg"].iloc[0] - VALID_SCORING[SELECTED["scoring"]][SEL_METRIC]) < 1e-12

e6_table = pd.DataFrame([{
    "M": fmt_vi(r.vocab_size, 0), "max_len": str(r.max_len), "Số luật": fmt_vi(r.n_rules, 0),
    "OOV": fmt_vi(r.oov_rate, 1, True), "Số truy vấn": fmt_vi(r.n_queries, 0),
    "RuleHitRate": fmt_vi(r.rule_hit_rate, 1, True), f"{SEL_METRIC} Luật + lai": fmt_vi(r.ndcg, 4),
    f"{SEL_METRIC} Top-Popular": fmt_vi(r.ndcg_top_popular, 4)} for r in E6.itertuples()])
write_md_table(e6_table, "e6_sensitivity",
               "Ảnh hưởng của kích thước vocabulary M và max_len trên tập kiểm định (ngưỡng và hàm điểm đã chọn)",
               widths=[1.6, 2.0, 1.6, 1.5, 1.6, 2.7, 2.5, 2.5], font=11)

LINE_MARKERS = ["o", "s", "^", "D"]
fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(7.4, 3.4))
for idx, max_len in enumerate(SENS["max_len"]):
    part = E6[E6["max_len"] == max_len].sort_values("vocab_size")
    ax_left.plot(part["vocab_size"], part["ndcg"], marker=LINE_MARKERS[idx], ms=7, lw=2, color=SERIES[idx],
                 label=f"Luật + lai, max_len = {max_len}")
    ax_right.plot(part["vocab_size"], part["rule_hit_rate"], marker=LINE_MARKERS[idx], ms=7, lw=2,
                  color=SERIES[idx])
reference = E6.drop_duplicates("vocab_size").sort_values("vocab_size")
ax_left.plot(reference["vocab_size"], reference["ndcg_top_popular"], color=MUTED, lw=1.5, ls=(0, (4, 3)),
             marker="o", ms=4, label="Top-Popular")
for ax, ylabel, percent in ((ax_left, SEL_METRIC, False), (ax_right, "RuleHitRate", True)):
    ax.set_xscale("log")
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xticks(SENS["vocab_sizes"], [fmt_vi(m, 0) for m in SENS["vocab_sizes"]])
    ax.yaxis.set_major_formatter(ViTickFormatter(percent))
    ax.set_xlabel("Kích thước vocabulary M (thang log)")
    ax.set_ylabel(ylabel)
fig.legend(*ax_left.get_legend_handles_labels(), loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.04))
fig.tight_layout(rect=(0, 0, 1, 0.92))
save_fig(fig, "fig4_14_sensitivity")

# %% [markdown]
# ### E7 – Độ ổn định theo seed chia dữ liệu
# Mỗi seed lấy mẫu và chia lại dữ liệu rồi chạy lại quy trình của mô hình cuối với tham số đã chọn (không chọn lại):
# khai phá trên train + validation, đánh giá trên tập kiểm thử của seed đó. Với từng seed, khác biệt NDCG@10 giữa
# Luật + lai và Top-Popular được kiểm định bằng bootstrap ghép cặp.

# %%
E7_METHODS = ["Top-Popular", "Item-kNN", "Luật thuần", "Luật + lai"]
METRIC_SHORT = {"precision": "P", "recall": "R", "hitrate": "HR", "ndcg": "NDCG"}
e7_rows, e7_diffs = [], []
for seed in CFG["seeds"]["stability"]:
    splits = sample_and_split(PRIOR, CFG["sample"], seed)
    assert_no_leakage(splits, CFG["sample"])
    mining_set = prepare_mining_set(build_transactions(PRIOR, splits["dev"]), CFG["vocab"]["size"])
    popular = popular_items(mining_set)
    itemsets = MINE(mining_set["encoded"], len(mining_set["vocab"]),
                    support_to_count(SELECTED["min_support"], mining_set["N"]), CFG["mining"]["max_len"])
    rules = rules_to_products(generate_rules(itemsets, mining_set["N"], SELECTED["min_confidence"]),
                              mining_set["vocab"])
    queries = make_queries(build_transactions(PRIOR, splits["test"]), mining_set["vocab"], HOLDOUT["target_ratio"],
                           HOLDOUT["min_basket"], CFG["seeds"]["holdout"])
    recommenders = {"Top-Popular": TopPopular(popular),
                    "Item-kNN": ItemKNN(mining_set["encoded"], mining_set["vocab"], SELECTED["knn_k"], popular),
                    "Luật thuần": RuleRecommender(rules, popular, SELECTED["scoring"], fill=False),
                    "Luật + lai": RuleRecommender(rules, popular, SELECTED["scoring"], fill=True)}
    per_query = {name: evaluate(recommenders[name], queries, KS) for name in E7_METHODS}
    for name in E7_METHODS:
        s = summarize(per_query[name])
        e7_rows.append({"seed": seed, "method": name, "n_rules": len(rules), "n_queries": len(queries),
                        **{m: s[f"{short}@{SEL_K}"] for m, short in METRIC_SHORT.items()},
                        "rule_hit_rate": s["RuleHitRate"]})
    boot = paired_bootstrap(per_query["Luật + lai"][SEL_METRIC], per_query["Top-Popular"][SEL_METRIC],
                            CFG["bootstrap"]["n_resamples"], CFG["bootstrap"]["ci"], CFG["seeds"]["split"])
    e7_diffs.append({"seed": seed, **boot, "significant": boot["low"] > 0 or boot["high"] < 0})
    print(f"seed {seed}: {len(rules)} luật, {len(queries)} truy vấn, chênh lệch NDCG {boot['mean_diff']:.4f}")
E7 = pd.DataFrame(e7_rows)
E7_DIFF = pd.DataFrame(e7_diffs)
save_csv(E7, "e7_stability")
save_csv(E7_DIFF, "e7_bootstrap")
# Seed chia du lieu chinh phai tai lap dung ket qua E4
main = E7[(E7["seed"] == CFG["seeds"]["split"]) & (E7["method"] == "Luật + lai")]
if len(main):
    assert abs(main["ndcg"].iloc[0] - E4[(E4["method"] == "Luật + lai") & (E4["K"] == SEL_K)]["ndcg"].iloc[0]) < 1e-12


def mean_sd(values, percent: bool = False) -> str:
    decimals = 1 if percent else 4
    return f"{fmt_vi(np.mean(values), decimals, percent)} ± {fmt_vi(np.std(values, ddof=1), decimals, percent)}"


e7_table = pd.DataFrame([{"Phương pháp": name,
                          **{f"{METRIC_LABEL[m]}@{SEL_K}": mean_sd(E7[E7["method"] == name][m]) for m in METRIC_SHORT},
                          "RuleHitRate": mean_sd(E7[E7["method"] == name]["rule_hit_rate"], percent=True)
                          if E7[E7["method"] == name]["rule_hit_rate"].notna().all() else "–"}
                         for name in E7_METHODS])
n_seeds, n_significant = len(E7_DIFF), int(E7_DIFF["significant"].sum())
write_md_table(e7_table, "e7_stability",
               f"Trung bình ± độ lệch chuẩn qua {n_seeds} seed chia dữ liệu trên tập kiểm thử; chênh lệch "
               f"{SEL_METRIC} giữa Luật + lai và Top-Popular là {mean_sd(E7_DIFF['mean_diff'])}, có ý nghĩa thống kê "
               f"ở {n_significant}/{n_seeds} seed", widths=[2.9, 2.6, 2.6, 2.6, 2.6, 2.7], font=10.5)

# %% [markdown]
# ### E8 – Phân tích theo nhóm truy vấn và độ thiên lệch về sản phẩm phổ biến (tập kiểm thử)
# Theo kích thước giỏ quan sát |B|; theo ngành hàng và nhóm độ phổ biến của sản phẩm mục tiêu (tỷ lệ sản phẩm mục tiêu
# xuất hiện trong 10 gợi ý đầu); ARP (4.5), Gini (4.6) và coverage của từng phương pháp.

# %%
GROUP_METHODS = ["Top-Popular", "Item-kNN", "Luật thuần", "Luật + lai"]
POP_RANK = {p: r + 1 for r, p in enumerate(DEV["vocab"])}       # hang pho bien tren du lieu khai pha
TIERS = CFG["groups"]["popularity_tiers"]
TIER_LABEL = [f"Hạng {fmt_vi(lo, 0)}–{fmt_vi(hi, 0)}" for lo, hi in TIERS]


def tier_of(product_id: int) -> str:
    rank = POP_RANK[product_id]
    return next(label for (lo, hi), label in zip(TIERS, TIER_LABEL) if lo <= rank <= hi)


basket_sizes = np.array([len(q.basket) for q in TEST_QUERIES])
size_bins = CFG["groups"]["basket_size_bins"]
e8_size = []
for i, (lo, hi) in enumerate(size_bins):
    mask = (basket_sizes >= lo) & (basket_sizes <= hi)
    label = str(lo) if lo == hi else (f"≥ {lo}" if i == len(size_bins) - 1 else f"{lo}–{hi}")
    e8_size.append({"bin": label, "n_queries": int(mask.sum()), "rule_hit_rate": RULE_HIT_TEST[mask].mean(),
                    **{name: PER_QUERY_TEST[name][SEL_METRIC].to_numpy()[mask].mean() for name in GROUP_METHODS}})
E8_SIZE = pd.DataFrame(e8_size)
save_csv(E8_SIZE, "e8_basket_size")
e8_size_table = pd.DataFrame([{"|B|": r["bin"], "Số truy vấn": fmt_vi(r["n_queries"], 0),
                               "RuleHitRate": fmt_vi(r["rule_hit_rate"], 1, True),
                               **dict(zip(GROUP_METHODS, bold_best([r[n] for n in GROUP_METHODS],
                                                                   [fmt_vi(r[n], 4) for n in GROUP_METHODS])))}
                              for r in e8_size])
write_md_table(e8_size_table, "e8_basket_size",
               f"{SEL_METRIC} theo kích thước giỏ quan sát trên tập kiểm thử (RuleHitRate của Luật + lai; giá trị tốt "
               "nhất mỗi hàng in đậm)", widths=[1.3, 2.0, 2.7, 2.6, 2.4, 2.5, 2.5], font=11)

target_rows = []
for idx, q in enumerate(TEST_QUERIES):
    top_items = {name: set(PER_QUERY_TEST[name]["items"].iat[idx][:SEL_K]) for name in METHODS}
    for y in q.targets:
        target_rows.append({"order_id": q.order_id, "product_id": y,
                            "department": PRODUCTS.at[y, "department_vi"], "tier": tier_of(y),
                            **{name: y in top_items[name] for name in METHODS}})
TARGETS = pd.DataFrame(target_rows)
save_csv(TARGETS, "e8_targets")
by_department = TARGETS.groupby("department")[GROUP_METHODS].mean().assign(
    n=TARGETS.groupby("department").size()).sort_values("n", ascending=False)
e8_department_table = pd.DataFrame([{"Ngành hàng": department, "Số mục tiêu": fmt_vi(r["n"], 0),
                                     **{name: fmt_vi(r[name], 1, True) for name in GROUP_METHODS}}
                                    for department, r in by_department.iterrows()])
write_md_table(e8_department_table, "e8_department",
               f"Tỷ lệ sản phẩm mục tiêu nằm trong {SEL_K} gợi ý đầu theo ngành hàng của sản phẩm mục tiêu (tập kiểm thử)",
               widths=[4.4, 2.2, 2.3, 2.3, 2.4, 2.4], font=10.5)

popularity_rows = []
for name, pq in PER_QUERY_TEST.items():
    hits = TARGETS.groupby("tier")[name].mean()
    popularity_rows.append({"method": name, "arp": arp(pq, SEL_K, POP_DEV), "gini": gini(pq, SEL_K, DEV["vocab"]),
                            "coverage": catalog_coverage(pq, SEL_K, len(DEV["vocab"])),
                            **{label: hits.get(label, np.nan) for label in TIER_LABEL}})
E8_POP = pd.DataFrame(popularity_rows)
save_csv(E8_POP, "e8_popularity")
tier_counts = TARGETS["tier"].value_counts()
e8_pop_table = pd.DataFrame([{"Phương pháp": r["method"], f"ARP@{SEL_K}": fmt_vi(r["arp"], 4),
                              f"Gini@{SEL_K}": fmt_vi(r["gini"], 3), f"Coverage@{SEL_K}": fmt_vi(r["coverage"], 1, True),
                              **{f"{label} ({fmt_vi(tier_counts.get(label, 0), 0)} mục tiêu)": fmt_vi(r[label], 1, True)
                                 for label in TIER_LABEL}} for r in popularity_rows])
write_md_table(e8_pop_table, "e8_popularity",
               f"Độ thiên lệch về sản phẩm phổ biến và tỷ lệ sản phẩm mục tiêu nằm trong {SEL_K} gợi ý đầu theo nhóm độ "
               "phổ biến (hạng tần suất trên dữ liệu khai phá)", widths=[2.4, 2.0, 2.0, 2.0, 2.5, 2.5, 2.6], font=10.5)

# %% [markdown]
# ### Hình 4.12: chất lượng gợi ý theo kích thước giỏ quan sát

# %%
fig, ax = plt.subplots(figsize=(7.2, 3.8))
width = 0.8 / len(GROUP_METHODS)
for idx, name in enumerate(GROUP_METHODS):
    x = np.arange(len(E8_SIZE)) + (idx - (len(GROUP_METHODS) - 1) / 2) * width
    ax.bar(x, E8_SIZE[name], width=width * 0.9, color=SERIES[list(METHODS).index(name)], label=name)
ax.set_xticks(range(len(E8_SIZE)), [f"|B| {b if b.startswith('≥') else '= ' + b}\n({fmt_vi(n, 0)} truy vấn)"
                                    for b, n in zip(E8_SIZE["bin"], E8_SIZE["n_queries"])])
ax.set_ylabel(SEL_METRIC)
ax.yaxis.set_major_formatter(ViTickFormatter())
ax.grid(axis="x", visible=False)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=len(GROUP_METHODS))
save_fig(fig, "fig4_12_by_basket_size")

# %% [markdown]
# ### Truy vấn ví dụ
# Năm truy vấn đầu tiên (theo order_id) thỏa từng tình huống: trúng nhờ luật, có luật nhưng trượt, giỏ một sản
# phẩm, mục tiêu toàn sản phẩm đuôi dài, đơn có sản phẩm ngoài vocabulary.

# %%
HYBRID = METHODS["Luật + lai"]
tail_from = TIERS[-1][0]


def product_names(items, highlight=frozenset()) -> str:
    return "; ".join(f"**{NAME[p]}**" if p in highlight else NAME[p] for p in items)


def recommendation_text(recs: list, targets: frozenset) -> str:
    return "; ".join((f"**{NAME[y]}**" if y in targets else NAME[y]) + ("†" if source == "rule" else "")
                     for y, _, source in recs)


situations = [
    ("Trúng nhờ luật", lambda q, recs: 2 <= len(q.basket) <= 5
     and any(y in q.targets and s == "rule" for y, _, s in recs)),
    ("Có luật nhưng trượt", lambda q, recs: 2 <= len(q.basket) <= 5 and any(s == "rule" for _, _, s in recs)
     and not any(y in q.targets for y, _, _ in recs)),
    ("Giỏ một sản phẩm", lambda q, recs: len(q.basket) == 1),
    ("Mục tiêu toàn hàng đuôi dài", lambda q, recs: len(q.basket) <= 5
     and all(POP_RANK[y] >= tail_from for y in q.targets)),
    ("Đơn có sản phẩm ngoài vocabulary", lambda q, recs: len(q.basket) <= 5
     and any(p not in POP_RANK for p in TX["test"][q.order_id])),
]
example_rows = []
used_orders = set()            # moi don chi minh hoa mot tinh huong (cac dieu kien co the trung nhau)
for label, condition in situations[:CFG["groups"]["n_examples"]]:
    for q in TEST_QUERIES:
        if q.order_id in used_orders:
            continue
        recs = HYBRID.recommend(q.basket, SEL_K)
        if condition(q, recs):
            used_orders.add(q.order_id)
            top5 = recs[:min(KS)]
            hits = sum(y in q.targets for y, _, _ in top5)
            oov = [p for p in TX["test"][q.order_id] if p not in POP_RANK]
            note = f"Trúng {hits}/{len(q.targets)} trong {min(KS)} gợi ý đầu"
            if oov:
                note += f"; bỏ {len(oov)} sản phẩm ngoài V"
            example_rows.append({"Tình huống": label, "Giỏ quan sát B": product_names(q.basket),
                                 "Tập mục tiêu H": product_names(sorted(q.targets)),
                                 f"{min(KS)} gợi ý đầu của Luật + lai": recommendation_text(top5, q.targets),
                                 "Kết quả": note})
            break
    else:
        print(f"Không có truy vấn cho tình huống: {label}")
write_md_table(pd.DataFrame(example_rows), "e8_examples",
               "Một số truy vấn ví dụ trên tập kiểm thử (sản phẩm đúng in đậm; † là gợi ý từ luật, còn lại từ danh sách "
               "phổ biến)", widths=[2.2, 4.0, 3.1, 4.9, 1.8], font=10)

# %% [markdown]
# ### Trực quan hóa tập luật của mô hình cuối (mục 4.7)

# %%
RANKED_RULES = FINAL_RULES.sort_values(["lift", "support_count", "confidence"], ascending=False).reset_index(drop=True)


def rule_table(rules: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([{"STT": str(i + 1), "Tiền đề X": " + ".join(NAME[p] for p in r.antecedent),
                          "Hệ quả Y": NAME[r.consequent], "σ(X ∪ Y)": fmt_vi(r.support_count, 0),
                          "Confidence": fmt_vi(r.confidence, 3), "Lift": fmt_vi(r.lift, 2)}
                         for i, r in enumerate(rules.itertuples())])


VISUAL = CFG["visual"]
write_md_table(rule_table(RANKED_RULES.head(VISUAL["top_rules_table"])), "top10_lift",
               f"{VISUAL['top_rules_table']} luật có lift cao nhất của mô hình cuối", widths=[1.3, 5.0, 3.7, 2.0, 2.4, 1.6],
               font=10.5)
write_md_table(rule_table(RANKED_RULES.head(VISUAL["top_rules_appendix"])), "top50_rules",
               f"{VISUAL['top_rules_appendix']} luật có lift cao nhất của mô hình cuối", widths=[1.0, 5.5, 4.1, 1.7, 2.2, 1.5],
               font=9)

fig, ax = plt.subplots(figsize=(7.2, 4.2))
points = ax.scatter(FINAL_RULES["support"], FINAL_RULES["confidence"], c=FINAL_RULES["lift"], cmap=SEQ_CMAP,
                    norm=LogNorm(vmin=1, vmax=FINAL_RULES["lift"].max()), s=8, alpha=0.75, linewidths=0)
ax.set_xscale("log")
ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=(1, 2, 5)))
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
    lambda v, _pos: fmt_vi(v, max(0, -math.floor(math.log10(v * 100))), percent=True) if v > 0 else ""))
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.yaxis.set_major_formatter(ViTickFormatter())
ax.set_xlabel("Support (thang log)")
ax.set_ylabel("Confidence")
colorbar = fig.colorbar(points, ax=ax, pad=0.02)
colorbar.set_label("Lift (thang log)")
colorbar.ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=(1, 2, 5)))
colorbar.ax.yaxis.set_major_formatter(log_formatter())
colorbar.ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
save_fig(fig, "fig4_9_rule_scatter")

# %%
import textwrap  # noqa: E402

import networkx as nx  # noqa: E402

LABEL_ROOM = 1.0      # khoang danh cho nhan quanh moi thanh phan (don vi bo cuc)
LABEL_WIDTH = 20      # so ky tu toi da moi dong nhan, toi da hai dong


def packed_layout(graph) -> dict:
    """Bo tri tung thanh phan lien thong rieng bang Kamada-Kawai roi xep cac thanh phan thanh hang; moi thanh phan
    duoc chua them khoang cho nhan o bon phia de nhan cua hai thanh phan canh nhau khong de len nhau."""
    components = sorted(nx.connected_components(graph.to_undirected()), key=lambda c: (-len(c), min(c)))
    row_width = 2.6 * math.sqrt(graph.number_of_nodes())
    positions, x, y, row_height = {}, 0.0, 0.0, 0.0
    for nodes in components:
        core = math.sqrt(len(nodes))
        width, height = core + 2 * LABEL_ROOM, core + 2 * LABEL_ROOM
        if x > 0 and x + width > row_width:
            x, y, row_height = 0.0, y - row_height, 0.0
        local = nx.kamada_kawai_layout(graph.subgraph(nodes).to_undirected())
        points = np.array(list(local.values()))
        span = np.ptp(points, axis=0)
        span[span == 0] = 1.0
        scaled = (points - points.min(axis=0)) / span * core
        for node, (px, py) in zip(local, scaled):
            positions[node] = (x + LABEL_ROOM + px, y - LABEL_ROOM - py)
        x += width
        row_height = max(row_height, height)
    return positions


def wrap_label(name: str) -> str:
    lines = textwrap.wrap(name, LABEL_WIDTH)
    return "\n".join(lines[:1] + [lines[1] + ("…" if len(lines) > 2 else "")] if len(lines) > 1 else lines)


network_rules = RANKED_RULES.head(VISUAL["top_rules_network"])
graph = nx.DiGraph()
for r in network_rules.itertuples():
    for a in r.antecedent:
        graph.add_edge(a, r.consequent, lift=r.lift, pair=len(r.antecedent) > 1)
positions = packed_layout(graph)
label_offset = 0.32 * LABEL_ROOM
lifts = np.array([d["lift"] for *_, d in graph.edges(data=True)])
widths = 0.8 + 2.7 * (lifts - lifts.min()) / max(lifts.max() - lifts.min(), 1e-9)
fig, ax = plt.subplots(figsize=(7.4, 6.6))
nx.draw_networkx_edges(graph, positions, ax=ax, width=widths, edge_color=SERIES[0], alpha=0.75, arrowsize=10,
                       connectionstyle="arc3,rad=0.12",
                       style=["dashed" if d["pair"] else "solid" for *_, d in graph.edges(data=True)])
nx.draw_networkx_nodes(graph, positions, ax=ax, node_size=60, node_color=BLUE_RAMP[1], edgecolors=INK2,
                       linewidths=0.6)
# Nhan dat ra phia ngoai thanh phan: nut nam tren tam thanh phan co nhan phia tren, nut duoi tam co nhan phia duoi
for component in nx.connected_components(graph.to_undirected()):
    center_y = np.mean([positions[p][1] for p in component])
    for p in component:
        x, y = positions[p]
        above = y >= center_y
        ax.text(x, y + (label_offset if above else -label_offset), wrap_label(NAME[p]), ha="center",
                va="bottom" if above else "top", fontsize=6.5, color=INK, zorder=3,
                bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none", "alpha": 0.85})
ax.set_axis_off()
ax.margins(0.08)
save_fig(fig, "fig4_10_rule_network")

# %%
# So lieu cho bao cao (muc 4.6-4.8)
SUMMARY["e6"] = {f"m{r.vocab_size}_len{r.max_len}": {"ndcg": fmt_vi(r.ndcg, 4), "rules": fmt_vi(r.n_rules, 0),
                                                     "rule_hit_rate": fmt_vi(r.rule_hit_rate, 1, True),
                                                     "oov": fmt_vi(r.oov_rate, 1, True)} for r in E6.itertuples()}
SUMMARY["e7"] = {METHOD_KEY[name]: {m: mean_sd(E7[E7["method"] == name][m]) for m in METRIC_SHORT}
                 for name in E7_METHODS}
SUMMARY["e7"].update({"diff_ndcg": mean_sd(E7_DIFF["mean_diff"]), "n_significant": str(n_significant),
                      "n_seeds": str(n_seeds)})
SUMMARY["e8"] = {"arp": {METHOD_KEY[r["method"]]: fmt_vi(r["arp"], 4) for r in popularity_rows},
                 "gini": {METHOD_KEY[r["method"]]: fmt_vi(r["gini"], 3) for r in popularity_rows}}
top_rule = RANKED_RULES.iloc[0]
SUMMARY["rules"] = {"n_rules": fmt_vi(len(FINAL_RULES), 0),
                    "top_lift": fmt_vi(top_rule["lift"], 2),
                    "top_rule": " + ".join(NAME[p] for p in top_rule["antecedent"]) + " → " + NAME[top_rule["consequent"]],
                    "share_len2": fmt_vi((FINAL_RULES["antecedent"].map(len) == 2).mean(), 1, True)}
show(E8_POP)

# %% [markdown]
# ## 7. Xuất kho luật cho hệ thống web và tổng hợp số liệu
#
# Kho luật SQLite dùng chung lược đồ `web/data/schema.sql` với backend. Kho gồm cấu hình được chọn (mặc định) và các
# cấu hình đối chứng: cấu hình của bản báo cáo trước, một mức support thấp hơn và một mức support cao hơn cấu hình
# chọn. Mọi cấu hình đều khai phá trên 80.000 đơn train + validation như mô hình cuối.

# %%
import sqlite3  # noqa: E402
from contextlib import closing  # noqa: E402
from datetime import datetime  # noqa: E402

ALGO_PREFIX = {"apriori": "ap", "fpgrowth": "fp", "eclat": "ec"}


def config_id(support: float, confidence: float) -> str:
    return f"{ALGO_PREFIX[CFG['mining']['selection_algorithm']]}_{fmt_support_en(support)}_{fmt_support_en(confidence)}"


def export_plan() -> list[dict]:
    """Cau hinh mac dinh dung dau, sau do cac cau hinh doi chung; bo cau hinh trung nhau."""
    support, confidence = SELECTED["min_support"], SELECTED["min_confidence"]
    i = SUPPORTS.index(support)
    plan = [(support, confidence, f"Cấu hình chọn theo {SEL_METRIC} trên tập kiểm định"),
            (*CFG["export"]["baseline_config"], "Cấu hình của bản báo cáo trước")]
    if i > 0:
        plan.append((SUPPORTS[i - 1], confidence, "min_support thấp hơn một mức so với cấu hình chọn"))
    if i + 1 < len(SUPPORTS):
        plan.append((SUPPORTS[i + 1], confidence, "min_support cao hơn một mức so với cấu hình chọn"))
    out, seen = [], set()
    for s, c, text in plan:
        if (s, c) not in seen:
            seen.add((s, c))
            out.append({"config_id": config_id(s, c), "min_support": s, "min_confidence": c, "description": text,
                        "is_default": int(not out)})
    return out


EXPORT_PLAN = export_plan()
EXPORTED_RULES = {}
for entry in EXPORT_PLAN:
    if entry["is_default"]:
        EXPORTED_RULES[entry["config_id"]] = FINAL_RULES
        continue
    itemsets = MINE(DEV["encoded"], len(DEV["vocab"]), support_to_count(entry["min_support"], DEV["N"]),
                    CFG["mining"]["max_len"])
    EXPORTED_RULES[entry["config_id"]] = rules_to_products(generate_rules(itemsets, DEV["N"], entry["min_confidence"]),
                                                           DEV["vocab"])

dev_counts = Counter(p for t in TX["dev"].values() for p in t)
vocab_set = set(DEV["vocab"])
created_at = datetime.now().isoformat(timespec="seconds")
PATHS["export_db"].parent.mkdir(parents=True, exist_ok=True)
PATHS["export_db"].unlink(missing_ok=True)
with closing(sqlite3.connect(PATHS["export_db"])) as con:
    con.executescript(PATHS["schema_sql"].read_text(encoding="utf-8"))
    con.executemany("INSERT INTO departments VALUES (?, ?, ?)",
                    [(int(r.department_id), r.department, DEPARTMENT_VI[r.department])
                     for r in DATA["departments"].itertuples()])
    con.executemany("INSERT INTO aisles VALUES (?, ?)", [(int(r.aisle_id), r.aisle) for r in DATA["aisles"].itertuples()])
    con.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
                    [(int(r.Index), r.product_name, int(r.aisle_id), int(r.department_id), dev_counts.get(r.Index, 0),
                      int(r.Index in vocab_set)) for r in PRODUCTS.itertuples()])
    for entry in EXPORT_PLAN:
        rules = EXPORTED_RULES[entry["config_id"]]
        con.execute("INSERT INTO mining_configs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (entry["config_id"], CFG["mining"]["selection_algorithm"], entry["min_support"],
                     entry["min_confidence"], CFG["mining"]["max_len"], len(DEV["vocab"]), DEV["N"], SELECTED["scoring"],
                     len(rules), entry["is_default"], entry["description"], created_at))
        con.executemany("INSERT INTO rules (config_id, antecedent_key, consequent_key, antecedent_len, support_count, "
                        "support, confidence, lift) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        [(entry["config_id"], ",".join(str(int(p)) for p in r.antecedent), str(int(r.consequent)),
                          len(r.antecedent), int(r.support_count), float(r.support), float(r.confidence), float(r.lift))
                         for r in rules.itertuples()])
        con.executemany("INSERT INTO popular_items VALUES (?, ?, ?, ?)",
                        [(entry["config_id"], rank + 1, int(p), int(c))
                         for rank, (p, c) in enumerate(zip(DEV["vocab"], DEV["counts"].tolist()))])
    con.commit()
print("Đã xuất", PATHS["export_db"], {e["config_id"]: len(EXPORTED_RULES[e["config_id"]]) for e in EXPORT_PLAN})


# %% [markdown]
# ### Kiểm tra kho luật đã xuất
# Đọc lại tệp SQLite: số luật mỗi cấu hình khớp DataFrame đã xuất, khóa tiền đề sắp tăng, đúng một cấu hình mặc
# định; với các luật lấy mẫu của cấu hình mặc định, gợi ý trên giỏ bằng đúng tiền đề phải chứa hệ quả.

# %%
with closing(sqlite3.connect(PATHS["export_db"])) as con:
    rule_counts = dict(con.execute("SELECT config_id, COUNT(*) FROM rules GROUP BY config_id"))
    assert rule_counts == {cid: len(rules) for cid, rules in EXPORTED_RULES.items() if len(rules)}
    assert all(con.execute("SELECT n_rules FROM mining_configs WHERE config_id = ?", (cid,)).fetchone()[0]
               == len(rules) for cid, rules in EXPORTED_RULES.items())
    keys = [k for (k,) in con.execute("SELECT antecedent_key FROM rules")]
    assert all([int(p) for p in k.split(",")] == sorted(int(p) for p in k.split(",")) for k in keys)
    defaults = con.execute("SELECT config_id FROM mining_configs WHERE is_default = 1").fetchall()
    assert len(defaults) == 1
    default_id = defaults[0][0]
    assert con.execute("SELECT COUNT(*) FROM products").fetchone()[0] == len(DATA["products"])
    assert con.execute("SELECT COUNT(*) FROM popular_items WHERE config_id = ?", (default_id,)).fetchone()[0] \
        == len(DEV["vocab"])
    sample = con.execute("SELECT antecedent_key, consequent_key FROM rules WHERE config_id = ? ORDER BY rule_id",
                         (default_id,)).fetchall()
recommender = RuleRecommender(EXPORTED_RULES[default_id], POPULAR_DEV, SELECTED["scoring"], fill=False)
step = max(1, len(sample) // 200)
for antecedent_key, consequent_key in sample[::step]:
    basket = tuple(int(p) for p in antecedent_key.split(","))
    assert int(consequent_key) in {y for y, _, _ in recommender.recommend(basket, len(DEV["vocab"]))}
print(f"Kho luật {PATHS['export_db'].name}: {rule_counts}; mặc định {default_id}")

# %% [markdown]
# ### Giỏ hàng cho đo độ trễ API (E9) và tệp số liệu tổng hợp
# `api_benchmark_carts.json` là danh sách giỏ quan sát lấy ngẫu nhiên (seed cố định) từ truy vấn của tập kiểm thử, dùng
# cho notebook đo độ trễ. `summary.json` chứa mọi số liệu đã định dạng mà báo cáo trích dẫn.

# %%
rng = np.random.default_rng(CFG["seeds"]["benchmark"])
n_carts = min(CFG["export"]["n_benchmark_carts"], len(TEST_QUERIES))
benchmark_carts = [list(TEST_QUERIES[i].basket) for i in sorted(rng.choice(len(TEST_QUERIES), n_carts, replace=False))]
PATHS["benchmark_carts"].parent.mkdir(parents=True, exist_ok=True)
PATHS["benchmark_carts"].write_text(json.dumps(benchmark_carts), encoding="utf-8")

speedup = (E1[E1["algorithm"] == "apriori"].set_index("min_support")["median_s"]
           / E1[E1["algorithm"] == "fpgrowth"].set_index("min_support")["median_s"]).dropna()
SUMMARY["e1"]["speedup_range"] = f"{fmt_vi(speedup.min(), 2)}–{fmt_vi(speedup.max(), 2)}"
SUMMARY["e1"]["speedup_range_en"] = f"{fmt_en(speedup.min(), 2)}–{fmt_en(speedup.max(), 2)}"

# Luat minh hoa o Hinh 1.1, tinh truc tiep tren du lieu khai pha cua mo hinh cuoi
example = CFG["visual"]["figure_1_1_rule"]
product_by_name = pd.Series(PRODUCTS.index, index=PRODUCTS["product_name"])
antecedent = {int(product_by_name[name]) for name in example["antecedent"]}
c = int(product_by_name[example["consequent"]])
n_a = sum(1 for t in TX["dev"].values() if antecedent <= set(t))
n_c = dev_counts[c]
n_ac = sum(1 for t in TX["dev"].values() if antecedent <= set(t) and c in t)
SUMMARY["figure_1_1_rule"] = {"antecedent": list(example["antecedent"]), "consequent": example["consequent"],
                              "support_count": fmt_vi(n_ac, 0), "support": fmt_vi(n_ac / DEV["N"], 4),
                              "confidence": fmt_vi(n_ac / n_a, 4), "lift": fmt_vi(n_ac * DEV["N"] / (n_a * n_c), 2)}
SUMMARY["export"] = {e["config_id"]: {"n_rules": fmt_vi(len(EXPORTED_RULES[e["config_id"]]), 0),
                                      "is_default": bool(e["is_default"])} for e in EXPORT_PLAN}
# Muc e9 do notebook 02 (do do tre API) ghi vao cung tep; giu lai khi chay lai notebook nay
summary_path = PATHS["results_dir"] / "summary.json"
if summary_path.exists():
    previous_summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if "e9" in previous_summary:
        SUMMARY["e9"] = previous_summary["e9"]
save_json(SUMMARY, "summary")
print("Đã ghi summary.json với các mục:", sorted(SUMMARY))
