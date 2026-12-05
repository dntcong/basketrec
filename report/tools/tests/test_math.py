# Kiem thu chuyen LaTeX sang OMML va trich cong thuc cua co tu file gop y goc
from pathlib import Path

import pytest

from report.tools.math_omml import M_NS, W_NS, latex_to_omml, load_teacher_equations

ROOT = Path(__file__).resolve().parents[3]
ORIGINAL = ROOT / "37_BaoCaoKhoaLuan_TanCuong_ThanhCong_GopY_GVHD.docx"


def _text(el) -> str:
    return "".join(t.text or "" for t in el.iter(f"{{{M_NS}}}t"))


@pytest.fixture(scope="module")
def teacher():
    return load_teacher_equations(ORIGINAL)


def test_latex_to_omml_returns_omath():
    el = latex_to_omml(r"\mathrm{conf}(X \to Y)=\frac{\sigma(X \cup Y)}{\sigma(X)}")
    assert el.tag == f"{{{M_NS}}}oMath"
    assert el.find(f".//{{{M_NS}}}f") is not None
    assert "conf" in _text(el)


def test_teacher_equations_extracted(teacher):
    assert len(teacher) == 48
    for key in ["1.1", "2.22", "3.15", "4.6", "5.3"]:
        assert key in teacher


def test_teacher_equation_has_no_number_text(teacher):
    text = _text(teacher["2.5"])
    assert "(2.5)" not in text
    assert "conf" in text


def test_teacher_equations_have_no_colour(teacher):
    for key, el in teacher.items():
        colours = [c.get(f"{{{W_NS}}}val") for c in el.iter(f"{{{W_NS}}}color")]
        assert all(v in (None, "000000", "auto") for v in colours), key
