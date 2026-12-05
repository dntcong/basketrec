# Kiem thu cac hinh quy trinh ve bang matplotlib: du 7 hinh, khong thieu glyph
import warnings

from report.tools.flow_figures import FIGURES, main


def test_flow_figures_render_without_missing_glyphs(tmp_path):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert main(["--out", str(tmp_path)]) == 0
    missing = [str(w.message) for w in caught if "missing from font" in str(w.message)]
    assert missing == []
    names = sorted(p.stem for p in tmp_path.glob("*.png"))
    assert names == sorted(FIGURES)
    assert sorted(FIGURES) == sorted(["problem_io", "research_process", "kdd_process", "two_stage_architecture",
                                      "data_split", "inverted_index", "hybrid_fill"])
