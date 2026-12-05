# Kiem thu phan tinh toan cua cac hinh minh hoa thuat toan (du lieu Bang 2.2, sigma_min = 2)
import pytest

from report.tools.concept_figures import (
    TOY_TRANSACTIONS, build_fp_tree, conditional_pattern_base, ranking_metrics, toy_apriori_levels,
)

BM, S, T, BO = "Bánh mì", "Sữa", "Trứng", "Bơ"


def fs(*items):
    return frozenset(items)


def test_toy_apriori_levels():
    levels = toy_apriori_levels(TOY_TRANSACTIONS, min_count=2)
    assert levels[0]["frequent"] == {fs(BM): 5, fs(S): 4, fs(T): 3, fs(BO): 2}
    assert levels[1]["frequent"] == {fs(BM, S): 3, fs(BM, T): 2, fs(BM, BO): 2, fs(S, T): 2}
    assert levels[1]["candidates"][fs(S, BO)] == 1 and levels[1]["candidates"][fs(T, BO)] == 0
    assert levels[2]["pruned"] == {fs(BM, S, BO), fs(BM, T, BO)}
    assert levels[2]["candidates"] == {fs(BM, S, T): 1}
    assert levels[2]["frequent"] == {}


def test_toy_fp_tree():
    order, root = build_fp_tree(TOY_TRANSACTIONS, min_count=2)
    assert order == [(BM, 5), (S, 4), (T, 3), (BO, 2)]
    bread = root.children[BM]
    assert bread.count == 5
    assert bread.children[S].count == 3
    assert bread.children[S].children[BO].count == 1
    assert root.children[S].count == 1 and root.children[S].children[T].count == 1
    base = conditional_pattern_base(root, BO)
    assert sorted(base) == sorted([((BM, S), 1), ((BM,), 1)])


def test_figures_render_without_missing_glyphs(tmp_path):
    import warnings

    from report.tools.concept_figures import main
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert main(["--out", str(tmp_path)]) == 0
    missing = [str(w.message) for w in caught if "missing from font" in str(w.message)]
    assert missing == []
    assert len(list(tmp_path.glob("*.png"))) == 7


def test_toy_ndcg():
    m = ranking_metrics(["c", "a", "d", "e", "b"], {"a", "b"}, k=5)
    assert m["precision"] == pytest.approx(0.4)
    assert m["recall"] == pytest.approx(1.0)
    assert m["hit"] == 1
    assert m["dcg"] == pytest.approx(1.0178, abs=1e-4)
    assert m["idcg"] == pytest.approx(1.6309, abs=1e-4)
    assert m["ndcg"] == pytest.approx(0.6241, abs=1e-4)


def test_basket_example_caption_uses_the_evidence_rule():
    from report.tools.concept_figures import rule_caption
    rule = {"antecedent": ["Organic Raspberries", "Organic Hass Avocado"], "consequent": "Bag of Organic Bananas",
            "support_count": "275", "support": "0,0034", "confidence": "0,4111", "lift": "3,52"}
    text = rule_caption(rule)
    assert "{Organic Raspberries, Organic Hass Avocado} → {Bag of Organic Bananas}" in text
    assert "275 đơn" in text and "confidence = 0,4111" in text and "lift = 3,52" in text
