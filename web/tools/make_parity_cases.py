"""Sinh ca kiem thu doi chieu giua dich vu web va notebook thuc nghiem.

Doc luat va danh sach pho bien cua cau hinh mac dinh trong basketrec.db, chay chinh ma RuleRecommender cua notebook
(lay tu experiments/src/01_basketrec_experiments.py) tren cac gio hang do do tre E9, ghi danh sach goi y mong doi
vao web/backend/test/fixtures/parity_cases.json. Kiem thu realdb.smoke.test.js goi API voi cung gio va so sanh.

Cach dung (tu thu muc goc repo): .venv/Scripts/python.exe web/tools/make_parity_cases.py
"""
import json
import math
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "experiments" / "src" / "01_basketrec_experiments.py"
DB_PATH = ROOT / "web" / "data" / "basketrec.db"
CARTS = ROOT / "experiments" / "results" / "api_benchmark_carts.json"
OUTPUT = ROOT / "web" / "backend" / "test" / "fixtures" / "parity_cases.json"
N_CASES = 300
TOP_N = 10


def notebook_recommender():
    """Thuc thi dung doan ma dinh nghia bo goi y bang luat trong notebook (khong chay phan con lai)."""
    source = NOTEBOOK.read_text(encoding="utf-8")
    start, end = source.index("SCORING_MODE = "), source.index("class TopPopular")
    namespace = {"math": math, "pd": pd, "defaultdict": defaultdict}
    exec(compile(source[start:end], str(NOTEBOOK), "exec"), namespace)
    return namespace["RuleRecommender"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as con:
        config_id, scoring, n_transactions = con.execute(
            "SELECT config_id, scoring, n_transactions FROM mining_configs WHERE is_default = 1").fetchone()
        rules = pd.read_sql_query(
            "SELECT antecedent_key, consequent_key, support_count, support, confidence, lift FROM rules "
            "WHERE config_id = ?", con, params=(config_id,))
        popular = [(pid, count / n_transactions) for pid, count in con.execute(
            "SELECT product_id, count FROM popular_items WHERE config_id = ? ORDER BY rank", (config_id,))]
    rules["antecedent"] = [tuple(int(p) for p in key.split(",")) for key in rules["antecedent_key"]]
    rules["consequent"] = rules["consequent_key"].astype(int)
    recommender = notebook_recommender()(rules, popular, scoring, fill=True)
    carts = json.loads(CARTS.read_text(encoding="utf-8"))[:N_CASES]
    cases = []
    for cart in carts:
        recs = recommender.recommend(tuple(cart), TOP_N)
        cases.append({"cart": cart, "expected": [{"product_id": y, "score": s, "source": src} for y, s, src in recs]})
    OUTPUT.write_text(json.dumps({"config_id": config_id, "top_n": TOP_N, "cases": cases}), encoding="utf-8")
    print(f"Đã ghi {len(cases)} ca đối chiếu cho cấu hình {config_id} vào {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
