# Kiem thu bang doi chieu bang, hinh cua bao cao voi nguon sinh ra
from report.tools.source_map import build_map


def test_every_numbered_table_and_figure_has_a_producer():
    rows = build_map()
    assert rows and all(r["number"] and r["producer"] for r in rows)
    for r in rows:
        if r["file"].startswith("experiments/"):
            assert ".ipynb, mục " in r["producer"] and "In [None]" not in r["producer"], r
