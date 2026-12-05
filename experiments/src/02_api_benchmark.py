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
# # Thí nghiệm E9 – Độ trễ API gợi ý (mục 5.4.2)
#
# Notebook đo độ trễ của `POST /recommend` khi BasketRec chạy trong container Docker
# (`docker compose -f web/docker-compose.yml up -d --build`). Có hai kịch bản: gửi tuần tự từng yêu cầu và nhiều người
# dùng đồng thời bằng Locust. Giỏ hàng là giỏ quan sát thật của tập kiểm thử do notebook 01 xuất ra. Mọi tham số nằm
# trong mục `api_benchmark` của `config.yaml`.

# %% [markdown]
# ## 0. Thiết lập

# %%
# Thu vien, cau hinh, duong dan
import json
import math
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import requests
import yaml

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


def load_config(path: Path) -> dict:
    """Cung quy uoc voi notebook 01: che do quick ghi ket qua vao thu muc rieng."""
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    profile = os.environ.get("BASKETREC_PROFILE") or cfg["run_profile"]
    if profile == "quick":
        cfg = deep_merge(cfg, cfg["quick"])
    cfg["profile"] = profile
    return cfg


CFG = load_config(EXP_DIR / "config.yaml")
BENCH = CFG["api_benchmark"]
PATHS = {key: (EXP_DIR / value).resolve() for key, value in CFG["paths"].items()}
for key in ("results_dir", "tables_dir", "figures_dir", "cache_dir"):
    PATHS[key].mkdir(parents=True, exist_ok=True)
print("Chế độ chạy:", CFG["profile"], "| dịch vụ:", BENCH["base_url"])

# %%
# Tien ich: dinh dang so, bang Markdown cho bao cao, kieu bieu do (giong notebook 01)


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
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return path


def show(obj) -> None:
    if IN_NOTEBOOK:
        from IPython.display import display
        display(obj)
    else:
        print(obj)


# Bang mau va kieu bieu do theo ky nang dataviz (cung bo mau voi notebook 01)
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
plt.rcParams.update({
    "font.family": ["Times New Roman", "Cambria Math", "DejaVu Serif"], "font.size": 11,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK, "axes.titlesize": 11, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 100, "savefig.dpi": 200,
})


def save_fig(fig, name: str) -> Path:
    path = PATHS["figures_dir"] / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    if IN_NOTEBOOK:
        plt.show()
    plt.close(fig)
    return path


# %% [markdown]
# ## 1. Kiểm tra trước khi đo
#
# Phân vị theo (3.15): $p_q = x_{(\lceil q n \rceil)}$ trên dãy độ trễ đã sắp tăng dần, không tính yêu cầu khởi động.
# Thông lượng theo (5.2): số yêu cầu chia tổng thời gian đo. Dịch vụ phải trả 200 cho `/health` trước khi đo.

# %%
def percentile(values, q: float) -> float:
    """Phan vi theo (3.15): phan tu thu ceil(q*n) cua day da sap tang dan (danh so tu 1)."""
    ordered = sorted(values)
    if not ordered:
        raise ValueError("Không có phép đo nào để tính phân vị")
    rank = math.ceil(round(q * len(ordered), 9))  # lam tron truoc de 0,95 x 20 khong thanh 19,000000000000004
    return ordered[max(rank, 1) - 1]


def throughput(n_requests: int, total_seconds: float) -> float:
    """Thong luong theo (5.2), yeu cau/giay."""
    return n_requests / total_seconds


def little_users(throughput_rps: float, mean_latency_s: float, mean_wait_s: float) -> float:
    """Dinh luat Little (5.3) ap cho ca vong lap cua nguoi dung ao: N = lambda x (W + Z),
    Z la thoi gian nghi trung binh giua hai yeu cau. Gia tri phai xap xi so nguoi dung that."""
    return round(throughput_rps * (mean_latency_s + mean_wait_s), 9)


# %%
def test_measures():
    values = list(range(1, 101))
    assert percentile(values, 0.50) == 50 and percentile(values, 0.95) == 95
    assert percentile(list(reversed(values)), 0.95) == 95          # khong phu thuoc thu tu dau vao
    assert percentile(list(range(1, 21)), 0.95) == 19               # ceil(0,95 x 20) = 19
    assert percentile([7.5], 0.95) == 7.5
    assert throughput(1000, 4.0) == 250
    assert little_users(throughput_rps=20, mean_latency_s=0.01, mean_wait_s=1.0) == 20.2


test_measures()
print("test_measures: đạt")


# %%
def check_service() -> dict:
    """Dich vu phai tra 200 cho /health; ghi lai cau hinh luat dang phuc vu de bao cao dung boi canh do."""
    url = BENCH["base_url"] + BENCH["health_path"]
    try:
        response = requests.get(url, timeout=BENCH["timeout_seconds"])
    except requests.RequestException as error:
        raise RuntimeError(f"Không kết nối được {url}. Hãy chạy: docker compose -f web/docker-compose.yml up -d") from error
    assert response.status_code == 200, f"{url} trả về {response.status_code}"
    health = response.json()
    assert health["status"] == "ok", health
    stats = requests.get(BENCH["base_url"] + BENCH["stats_path"], timeout=BENCH["timeout_seconds"]).json()
    return {"active_config": health["active_config"], "n_rules": stats["n_rules"], "scoring": stats["scoring"]}


SERVICE = check_service()
CARTS = json.loads(PATHS["benchmark_carts"].read_text(encoding="utf-8"))
print(f"Dịch vụ sẵn sàng: cấu hình {SERVICE['active_config']} ({SERVICE['n_rules']:,} luật, hàm điểm "
      f"{SERVICE['scoring']}); {len(CARTS):,} giỏ hàng thử, cỡ giỏ trung vị {np.median([len(c) for c in CARTS]):.0f}")

# %% [markdown]
# ## 2. Kịch bản tuần tự
#
# Một máy khách gửi lần lượt từng yêu cầu trên một kết nối giữ sống. Giỏ được chọn ngẫu nhiên có lặp lại với seed cố
# định. Các yêu cầu khởi động không được tính. Độ trễ phía máy khách đo bằng `time.perf_counter`; độ trễ phía máy chủ
# là trường `latency_ms` do API trả về. Phép đo chính gọi địa chỉ IPv4 127.0.0.1. Chạy thêm một lượt qua `localhost`:
# trên Docker Desktop cho Windows, tên này phân giải ra `::1` trước và đường chuyển tiếp IPv6 cộng thêm độ trễ cho mỗi
# yêu cầu, nên số đo được báo riêng.

# %%
def run_sequential(n_warmup: int, n_measured: int, base_url: str) -> tuple[pd.DataFrame, float]:
    rng = np.random.default_rng(CFG["seeds"]["benchmark"])
    picks = rng.integers(0, len(CARTS), size=n_warmup + n_measured)
    url = base_url + BENCH["recommend_path"]
    rows = []
    with requests.Session() as session:
        for i, index in enumerate(picks):
            if i == n_warmup:
                started = time.perf_counter()
            body = {"cart_items": CARTS[index], "top_n": BENCH["top_n"]}
            t0 = time.perf_counter()
            response = session.post(url, json=body, timeout=BENCH["timeout_seconds"])
            client_ms = (time.perf_counter() - t0) * 1000
            if i >= n_warmup:
                ok = response.status_code == 200
                rows.append({"client_ms": client_ms, "server_ms": response.json()["latency_ms"] if ok else np.nan,
                             "ok": int(ok), "cart_size": len(CARTS[index])})
        total_s = time.perf_counter() - started
    return pd.DataFrame(rows), total_s


SEQ, SEQ_TOTAL_S = run_sequential(BENCH["sequential_warmup"], BENCH["sequential_requests"], BENCH["base_url"])
SEQ_LOCALHOST, SEQ_LOCALHOST_S = run_sequential(BENCH["sequential_warmup"], BENCH["sequential_requests"],
                                                BENCH["localhost_url"])
for label, log, total in [(BENCH["base_url"], SEQ, SEQ_TOTAL_S), (BENCH["localhost_url"], SEQ_LOCALHOST, SEQ_LOCALHOST_S)]:
    print(f"Tuần tự qua {label}: {len(log):,} yêu cầu trong {total:.1f} s; "
          f"p95 máy khách {percentile(log['client_ms'], 0.95):.2f} ms")

# %% [markdown]
# ## 3. Kịch bản nhiều người dùng đồng thời (Locust)
#
# Locust chạy không giao diện với từng mức tải trong `users`. Mỗi người dùng ảo gửi một giỏ ngẫu nhiên rồi nghỉ ngẫu
# nhiên đều trong khoảng `wait_seconds`. Chỉ tính các yêu cầu sau khi đã tạo đủ người dùng (bỏ giai đoạn tăng tải).

# %%
def run_locust(users: int) -> pd.DataFrame:
    log_path = PATHS["cache_dir"] / f"e9_locust_{users}.csv"
    env = {**os.environ,
           "BASKETREC_CARTS": str(PATHS["benchmark_carts"]), "BASKETREC_LATENCY_CSV": str(log_path),
           "BASKETREC_TOP_N": str(BENCH["top_n"]), "BASKETREC_RECOMMEND_PATH": BENCH["recommend_path"],
           "BASKETREC_WAIT_MIN": str(BENCH["wait_seconds"][0]), "BASKETREC_WAIT_MAX": str(BENCH["wait_seconds"][1])}
    command = [sys.executable, "-m", "locust", "-f", str(EXP_DIR / "locustfile.py"), "--headless",
               "--users", str(users), "--spawn-rate", str(BENCH["spawn_rate"]), "--run-time", str(BENCH["duration"]),
               "--host", BENCH["base_url"], "--only-summary", "--loglevel", "WARNING"]
    result = subprocess.run(command, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not log_path.exists() or log_path.stat().st_size == 0:
        raise RuntimeError(f"Locust không ghi được số liệu ở mức {users} người dùng:\n{result.stderr[-2000:]}")
    log = pd.read_csv(log_path)
    ramp_end = log["t"].min() + users / BENCH["spawn_rate"]
    return log[log["t"] >= ramp_end].reset_index(drop=True)


LOCUST = {}
for users in BENCH["users"]:
    LOCUST[users] = run_locust(users)
    print(f"{users} người dùng: {len(LOCUST[users]):,} yêu cầu sau giai đoạn tăng tải; "
          f"p95 máy khách {percentile(LOCUST[users]['client_ms'], 0.95):.2f} ms")

# %% [markdown]
# ## 4. Tổng hợp và kiểm tra định luật Little
#
# Với mỗi kịch bản: thông lượng $\lambda$ theo (5.2), phân vị p50, p95, p99 theo (3.15) trên các yêu cầu thành công, tỷ lệ
# lỗi. Định luật Little (5.3) cho số yêu cầu đang được xử lý $L = \lambda W$. Áp cho cả vòng lặp của người dùng ảo
# (chờ phản hồi $W$ rồi nghỉ trung bình $\bar Z$), $\lambda (W + \bar Z)$ phải xấp xỉ số người dùng $N$; sai lệch nhỏ
# cho thấy số đo thông lượng và độ trễ nhất quán với nhau.

# %%
def summarize(name: str, kind: str, log: pd.DataFrame, users: int | None, total_s: float | None = None) -> dict:
    ok = log[log["ok"] == 1]
    server = pd.to_numeric(ok["server_ms"], errors="coerce").dropna()
    total_s = total_s if total_s is not None else log["t"].max() - log["t"].min()
    rate = throughput(len(log), total_s)
    mean_latency_s = log["client_ms"].mean() / 1000
    row = {"scenario": name, "kind": kind, "users": users or 1, "n_requests": len(log), "duration_s": total_s,
           "throughput_rps": rate, "client_p50_ms": percentile(ok["client_ms"], 0.50),
           "client_p95_ms": percentile(ok["client_ms"], 0.95), "client_p99_ms": percentile(ok["client_ms"], 0.99),
           "client_mean_ms": ok["client_ms"].mean(),
           "server_p50_ms": percentile(server, 0.50), "server_p95_ms": percentile(server, 0.95),
           "error_rate": 1 - len(ok) / len(log), "little_L": rate * mean_latency_s,
           "little_N": np.nan, "little_dev": np.nan}
    if users:
        row["little_N"] = little_users(rate, mean_latency_s, float(np.mean(BENCH["wait_seconds"])))
        row["little_dev"] = abs(row["little_N"] - users) / users
    return row


E9 = pd.DataFrame([summarize("Tuần tự (127.0.0.1)", "sequential", SEQ, None, SEQ_TOTAL_S),
                   summarize("Tuần tự (localhost, ::1)", "sequential_localhost", SEQ_LOCALHOST, None, SEQ_LOCALHOST_S)]
                  + [summarize(f"{users} người dùng", "locust", LOCUST[users], users) for users in BENCH["users"]])
E9.to_csv(PATHS["results_dir"] / "e9_latency.csv", index=False, encoding="utf-8")

e9_table = pd.DataFrame({
    "Kịch bản": E9["scenario"],
    "Số yêu cầu": [fmt_vi(v, 0) for v in E9["n_requests"]],
    "Thông lượng (yêu cầu/s)": [fmt_vi(v, 1) for v in E9["throughput_rps"]],
    "p50 máy khách (ms)": [fmt_vi(v, 2) for v in E9["client_p50_ms"]],
    "p95 máy khách (ms)": [fmt_vi(v, 2) for v in E9["client_p95_ms"]],
    "p99 máy khách (ms)": [fmt_vi(v, 2) for v in E9["client_p99_ms"]],
    "p95 máy chủ (ms)": [fmt_vi(v, 2) for v in E9["server_p95_ms"]],
    "Tỷ lệ lỗi": [fmt_vi(v, 2, percent=True) for v in E9["error_rate"]],
    "L = λW": [fmt_vi(v, 2) for v in E9["little_L"]],
    "λ(W + Z̄)": [fmt_vi(v, 1) for v in E9["little_N"]],
})
write_md_table(e9_table, "e9_latency",
               f"Độ trễ và thông lượng của API gợi ý (cấu hình {SERVICE['active_config']}, {BENCH['top_n']} gợi ý mỗi "
               f"yêu cầu; Locust gọi 127.0.0.1, mỗi người dùng nghỉ {fmt_vi(BENCH['wait_seconds'][0], 1)}–"
               f"{fmt_vi(BENCH['wait_seconds'][1], 1)} s giữa hai yêu cầu, Z̄ = {fmt_vi(np.mean(BENCH['wait_seconds']), 1)} s; "
               "với Locust, thông lượng là tải do người dùng ảo đặt vào, xấp xỉ N/(W + Z̄))",
               widths=[2.3, 1.4, 1.6, 1.5, 1.5, 1.5, 1.5, 1.3, 1.3, 1.6], font=10.5)
show(e9_table)

little_ok = bool((E9["little_dev"].dropna() <= BENCH["little_tolerance"]).all())
print("Định luật Little:", "nhất quán" if little_ok else "sai lệch lớn hơn ngưỡng",
      f"(sai lệch lớn nhất {E9['little_dev'].max():.1%}, ngưỡng {BENCH['little_tolerance']:.0%})")

# %% [markdown]
# ## 5. Hình 5.9 và 5.10

# %%
# Hinh 5.9: phan bo do tre phia may khach, truc hoanh thang log vi duoi phan bo dai
report_users = BENCH["report_users"]
hist_series = [("Tuần tự, 1 máy khách", SEQ["client_ms"]),
               (f"{report_users} người dùng đồng thời", LOCUST[report_users]["client_ms"])]
low = min(s.min() for _, s in hist_series)
high = max(s.max() for _, s in hist_series)
bins = np.geomspace(low, high, BENCH["histogram_bins"] + 1)
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for i, (label, values) in enumerate(hist_series):
    ax.hist(values, bins=bins, histtype="step", linewidth=1.8, color=SERIES[i], label=label,
            weights=np.full(len(values), 100 / len(values)))
    p95 = percentile(values, 0.95)
    ax.axvline(p95, color=SERIES[i], linestyle="--", linewidth=1)
    ax.annotate(f"p95 = {fmt_vi(p95, 1)} ms", xy=(p95, 1), xycoords=("data", "axes fraction"),
                xytext=(4, -14 - 14 * i), textcoords="offset points", color=INK2, fontsize=10)
ax.set_xscale("log")
ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: fmt_vi(v, 0 if v >= 1 else 1)))
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=6, integer=True))  # moc nguyen de nhan khong bi lam tron
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: fmt_vi(v, 0) + "%"))
ax.set_xlabel("Độ trễ phía máy khách (ms, thang log)")
ax.set_ylabel("Tỷ lệ yêu cầu")
ax.legend(loc="upper right")
save_fig(fig, "fig5_9_latency_hist")

# %%
# Hinh 5.10: p95 phia may khach va phia may chu theo so nguoi dung dong thoi
load = E9[E9["kind"] == "locust"]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for i, (column, label) in enumerate([("client_p95_ms", "Phía máy khách"), ("server_p95_ms", "Phía máy chủ")]):
    ax.plot(load["users"], load[column], color=SERIES[i], linewidth=2, marker="o", markersize=7, label=label)
    for users, value in zip(load["users"], load[column]):
        ax.annotate(fmt_vi(value, 1), (users, value), xytext=(0, 8), textcoords="offset points", ha="center",
                    fontsize=10, color=INK2)
target = BENCH["target_p95_ms"]
top = max(load["client_p95_ms"].max(), load["server_p95_ms"].max())
if target <= 1.5 * top:
    ax.axhline(target, color=MUTED, linestyle="--", linewidth=1)
    ax.annotate(f"Mục tiêu {fmt_vi(target, 0)} ms", xy=(0, target), xycoords=("axes fraction", "data"),
                xytext=(4, 4), textcoords="offset points", color=INK2, fontsize=10)
    ax.set_ylim(0, max(top, target) * 1.15)
else:
    ax.annotate(f"Mục tiêu p95 dưới {fmt_vi(target, 0)} ms (nằm ngoài khung hình)", xy=(0.01, 0.97),
                xycoords="axes fraction", va="top", color=INK2, fontsize=10)
    ax.set_ylim(0, top * 1.3)
ax.set_xticks(load["users"])
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: fmt_vi(v, 0)))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: fmt_vi(v, 0)))
ax.set_xlabel("Số người dùng đồng thời")
ax.set_ylabel("Độ trễ p95 (ms)")
ax.legend(loc="center right")
save_fig(fig, "fig5_10_p95_by_users")

# %% [markdown]
# ## 6. Ghi số liệu cho báo cáo
#
# Mục `e9` được gộp vào `results/summary.json` (do notebook 01 tạo) mà không đụng tới các mục khác.

# %%
locust_rows = E9[E9["kind"] == "locust"]
row = locust_rows[locust_rows["users"] == report_users].iloc[0]
peak = locust_rows.iloc[-1]
seq = E9[E9["kind"] == "sequential"].iloc[0]
local = E9[E9["kind"] == "sequential_localhost"].iloc[0]
meets_target = bool((E9["client_p95_ms"] < BENCH["target_p95_ms"]).all())
report_ok = LOCUST[report_users][LOCUST[report_users]["ok"] == 1]      # yeu cau thanh cong o muc tai bao cao
E9_SUMMARY = {
    "users": fmt_vi(report_users, 0),
    "p95_ms": fmt_vi(row["client_p95_ms"], 1), "p95_ms_en": fmt_en(row["client_p95_ms"], 1),
    "p50_ms": fmt_vi(row["client_p50_ms"], 1), "p99_ms": fmt_vi(row["client_p99_ms"], 1),
    "server_p95_ms": fmt_vi(row["server_p95_ms"], 2),
    "throughput": fmt_vi(row["throughput_rps"], 1), "error_rate": fmt_vi(row["error_rate"], 2, percent=True),
    "seq_p50_ms": fmt_vi(seq["client_p50_ms"], 2), "seq_p95_ms": fmt_vi(seq["client_p95_ms"], 2),
    "seq_p99_ms": fmt_vi(seq["client_p99_ms"], 2), "max_users_p99_ms": fmt_vi(peak["client_p99_ms"], 1),
    "seq_server_p95_ms": fmt_vi(seq["server_p95_ms"], 2), "seq_throughput": fmt_vi(seq["throughput_rps"], 0),
    "localhost_seq_p50_ms": fmt_vi(local["client_p50_ms"], 1), "localhost_seq_p95_ms": fmt_vi(local["client_p95_ms"], 1),
    "localhost_overhead_ms": fmt_vi(local["client_p50_ms"] - seq["client_p50_ms"], 0),
    "max_users": fmt_vi(peak["users"], 0), "max_users_p95_ms": fmt_vi(peak["client_p95_ms"], 1),
    "slow_ms": fmt_vi(BENCH["slow_ms"], 0), "max_ms": fmt_vi(report_ok["client_ms"].max(), 1),
    "n_slow": fmt_vi(int((report_ok["client_ms"] > BENCH["slow_ms"]).sum()), 0),
    "target_ms": fmt_vi(BENCH["target_p95_ms"], 0), "target_met": "đạt" if meets_target else "chưa đạt",
    "little_max_dev": fmt_vi(E9["little_dev"].max(), 1, percent=True), "little_ok": little_ok,
    "active_config": SERVICE["active_config"], "n_rules": fmt_vi(SERVICE["n_rules"], 0),
    "duration": str(BENCH["duration"]), "measured_on": time.strftime("%Y-%m-%d"),
    "host": f"{platform.system()} {platform.release()}",
}
summary_path = PATHS["results_dir"] / "summary.json"
summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
summary["e9"] = E9_SUMMARY
with open(summary_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)
show(pd.Series(E9_SUMMARY, name="e9"))
print("Mục tiêu p95 dưới", BENCH["target_p95_ms"], "ms ở mọi mức tải:", E9_SUMMARY["target_met"])
