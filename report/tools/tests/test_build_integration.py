# Kiem thu tich hop: dung bao cao mau nho roi doc lai bang python-docx
import json
from pathlib import Path

import docx
import pytest
from docx.oxml.ns import qn
from docx.shared import Emu

from report.tools.build_report import build
from report.tools.check_report import caption_numbers, text_problems

ROOT = Path(__file__).resolve().parents[3]
FIX = ROOT / "report" / "tools" / "tests" / "fixtures" / "mini"
TEMPLATE = ROOT / "37_BaoCaoKhoaLuan_TanCuong_ThanhCong_GopY_GVHD.docx"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("build") / "mini.docx"
    stats = build(src_dir=FIX, out_path=out, base_dir=ROOT, template=TEMPLATE, draft=False, results_json=None)
    return out, stats


def _cm(value) -> float:
    return round(Emu(value).cm, 2)


def test_build_mini_document(built):
    out, stats = built
    d = docx.Document(str(out))

    # Kho giay A4 va le 3/2/2,5/2,5 cm cho moi section
    assert len(d.sections) == 3
    for s in d.sections:
        assert (_cm(s.page_width), _cm(s.page_height)) == (21.0, 29.7)
        assert (_cm(s.left_margin), _cm(s.right_margin), _cm(s.top_margin), _cm(s.bottom_margin)) == (3.0, 2.0, 2.5, 2.5)

    # Bia khong so trang; phan dau so La Ma; noi dung so A Rap tu 1
    cover, front, main = d.sections
    pg = lambda s: s._sectPr.find(qn("w:pgNumType"))
    assert cover._sectPr.find(qn("w:footerReference")) is None and pg(cover) is None
    assert (pg(front).get(qn("w:fmt")), pg(front).get(qn("w:start"))) == ("lowerRoman", "1")
    assert (pg(main).get(qn("w:fmt")), pg(main).get(qn("w:start"))) == ("decimal", "1")
    assert front.header.paragraphs[0].text == "Khóa luận tốt nghiệp"

    paras = d.paragraphs
    body = "\n".join(p.text for p in paras)
    assert "ĐỀ TÀI THỬ NGHIỆM TRÌNH DỰNG" in body and "A TEST TITLE" in body

    fig_caps = [p.text for p in paras if p.style.name == "Caption Figure"]
    tbl_caps = [p.text for p in paras if p.style.name == "Caption Table"]
    assert fig_caps == ["Hình 1.1. Hình minh họa"]
    assert tbl_caps == ["Bảng 1.1. Bảng minh họa"]

    eqs = [p for p in paras if p.style.name == "Equation"]
    assert len(eqs) == 2
    for p in eqs:
        assert p._p.find(f".//{M}oMath") is not None
        assert "SEQ Equation" in "".join(t.text for t in p._p.iter(qn("w:instrText")))
    assert eqs[0].text.endswith("(2.1)") and eqs[1].text.endswith("(2.2)")
    sizes = {sz.get(qn("w:val")) for sz in eqs[1]._p.iter(qn("w:sz")) if sz.getparent().getparent().tag == f"{M}r"}
    assert sizes == {"22"}

    assert "xem Hình 1.1, Bảng 1.1." in body
    assert "Công thức (2.1) và [1], [2], xem mục 1.1." in body

    dots = [p for p in paras if p.style.name == "Dotted Line"]
    assert len(dots) == 2 and dots[0].text == "Nhận xét:\t" and dots[1].text == "\t"
    tab = d.styles["Dotted Line"].element.find(".//" + qn("w:tab"))
    assert (tab.get(qn("w:val")), tab.get(qn("w:leader"))) == ("right", "dot")

    refs = [p.text for p in paras if p.style.name == "Reference Item"]
    assert len(refs) == 2
    assert refs[0].startswith("[1] G. Adomavicius and A. Tuzhilin")
    assert refs[1].startswith("[2] R. Agrawal, T. Imieliński, and A. Swami")
    assert stats["figures"] == 1 and stats["tables"] == 1 and stats["equations"] == 2 and stats["references"] == 2


def test_numbers_manifest_matches_document(built):
    out, _ = built
    manifest = json.loads(out.with_suffix(".manifest.json").read_text(encoding="utf-8"))
    assert caption_numbers(out) == manifest["numbers"]
    assert manifest["numbers"] == [["fig", "1.1"], ["tbl", "1.1"], ["eq", "2.1"], ["eq", "2.2"]]


def test_math_only_cell_stays_inline(built):
    # O bang chi chua mot cong thuc phai co them run van ban de Word khong coi la cong thuc hien thi (can giua)
    out, _ = built
    d = docx.Document(str(out))
    cell_p = d.tables[0].rows[1].cells[1].paragraphs[0]
    assert cell_p._p.find(f".//{M}oMath") is not None
    assert any(r.text for r in cell_p.runs)


def test_short_code_and_algorithm_blocks_do_not_split(built):
    # Khoi ma, thuat toan ngan khong bi tach qua trang (dong bang cantSplit), de chu thich khong nam lai mot minh
    out, _ = built
    d = docx.Document(str(out))
    boxed = [t for t in d.tables if t.rows[0].cells[0].paragraphs[0].style.name in ("Code Line", "Algorithm Line")]
    assert len(boxed) == 2
    for table in boxed:
        tr_pr = table.rows[0]._tr.trPr
        assert tr_pr is not None and tr_pr.find(qn("w:cantSplit")) is not None


def test_check_report_flags_leftovers(tmp_path):
    d = docx.Document()
    d.add_paragraph("Cô góp ý: sửa lại mục này.")
    d.add_paragraph("Giá trị chưa có [..] ở đây.")
    d.add_paragraph("MSSV: [..]")
    path = tmp_path / "x.docx"
    d.save(str(path))
    problems = text_problems(path)
    assert any("Cô góp ý" in p for p in problems)
    assert any("[..]" in p and "Giá trị chưa có" in p for p in problems)
    assert not any("MSSV" in p for p in problems)
