# Kiem thu danh so hinh, bang, cong thuc, thuat toan, muc va tham chieu cheo
from pathlib import Path

import pytest

from report.tools.mdparse import Algorithm, Equation, Figure, Heading, Table, Text
from report.tools.numbering import assign_numbers


def fig(label=None):
    return Figure(path=Path("x.png"), caption=[Text("h")], label=label)


def tbl(label=None, caption=True):
    return Table(caption=[Text("b")] if caption else None, label=label, header=[], rows=[])


def test_numbers_reset_per_chapter():
    ch1 = [Heading(1, "Một"), fig(), fig(), fig()]
    second = fig("fig:second")
    ch2 = [Heading(1, "Hai"), fig(), second]
    reg = assign_numbers([ch1, ch2])
    assert reg.number("fig:second") == "2.2"
    assert reg.number_of(second) == "2.2"
    assert reg.number_of(ch1[3]) == "1.3"


def test_xref_texts():
    ch1 = [Heading(1, "Giới thiệu")]
    ch2 = [Heading(1, "Lý thuyết"), tbl("tbl:toy"), fig(), fig(), fig("fig:fp"),
           *[Equation("x", None) for _ in range(4)], Equation("y", None, label="eq:conf"),
           Algorithm(title="Apriori", label="algo:apriori", lines=[])]
    ch3 = [
        Heading(1, "Phương pháp", label="sec:method"),
        *[Heading(2, f"m{i}") for i in range(6)],
        Heading(2, "Xếp hạng", label="sec:ranking"),
        Heading(3, "Chi tiết", label="sec:detail"),
    ]
    reg = assign_numbers([ch1, ch2, ch3])
    assert reg.label_text("fig:fp") == "Hình 2.3"
    assert reg.label_text("tbl:toy") == "Bảng 2.1"
    assert reg.label_text("eq:conf") == "(2.5)"
    assert reg.label_text("sec:ranking") == "mục 3.7"
    assert reg.label_text("sec:detail") == "mục 3.7.1"
    assert reg.label_text("sec:method") == "Chương 3"
    assert reg.label_text("algo:apriori") == "Thuật toán 2.1"


def test_unknown_xref_raises():
    reg = assign_numbers([[Heading(1, "A"), fig("fig:a")]])
    with pytest.raises(KeyError, match="fig:khong_co"):
        reg.label_text("fig:khong_co")


def test_duplicate_label_raises():
    with pytest.raises(ValueError, match="fig:a"):
        assign_numbers([[Heading(1, "A"), fig("fig:a"), fig("fig:a")]])


def test_uncaptioned_table_not_numbered():
    t_plain = tbl(caption=False)
    t_cap = tbl("tbl:x")
    reg = assign_numbers([[Heading(1, "A"), t_plain, t_cap]])
    assert reg.number_of(t_plain) is None
    assert reg.number("tbl:x") == "1.1"


def test_appendix_letters():
    appendix = [Heading(1, "PHỤ LỤC", numbered=False),
                Heading(2, "Phụ lục A. Cấu hình môi trường", numbered=False), tbl("tbl:env"),
                Heading(2, "Phụ lục B. Kết quả đầy đủ", numbered=False), tbl(), tbl("tbl:full")]
    reg = assign_numbers([[Heading(1, "Một"), tbl()], appendix])
    assert reg.label_text("tbl:env") == "Bảng A.1"
    assert reg.label_text("tbl:full") == "Bảng B.2"


def test_captioned_item_outside_chapter_raises():
    with pytest.raises(ValueError, match="ngoài chương"):
        assign_numbers([[Heading(1, "LỜI CAM ĐOAN", numbered=False), fig()]])
