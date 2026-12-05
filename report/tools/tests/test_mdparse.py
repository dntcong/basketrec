# Kiem thu bo phan tich Markdown mo rong dung cho bao cao
from pathlib import Path

import pytest

from report.tools.mdparse import (
    Algorithm, Bold, Cite, Code, CodeBlock, Directive, Equation, Figure,
    Heading, Italic, LineBreak, ListBlock, Math, PageBreak, Paragraph, Table,
    Text, XRef, parse_markdown,
)


def parse(text, values=None, base_dir=Path("."), draft=False):
    return parse_markdown(text, base_dir=base_dir, values=values or {}, draft=draft)


def test_heading_levels_and_labels():
    blocks = parse("# Giới thiệu đề tài {#sec:intro}\n\n## Bối cảnh\n\n### Chi tiết {#sec:detail}\n\n#! LỜI CAM ĐOAN\n")
    assert blocks == [
        Heading(level=1, text="Giới thiệu đề tài", label="sec:intro", numbered=True),
        Heading(level=2, text="Bối cảnh", label=None, numbered=True),
        Heading(level=3, text="Chi tiết", label="sec:detail", numbered=True),
        Heading(level=1, text="LỜI CAM ĐOAN", label=None, numbered=False),
    ]


def test_paragraph_inline_tokens():
    blocks = parse(r"Luật $X \to Y$ có **conf** cao [@agrawal1993] (xem @fig:lattice).")
    assert blocks == [Paragraph(inlines=[
        Text("Luật "), Math(r"X \to Y"), Text(" có "), Bold("conf"), Text(" cao "),
        Cite(["agrawal1993"]), Text(" (xem "), XRef("fig:lattice"), Text(")."),
    ], style=None)]


def test_equation_ref_in_parentheses_is_not_wrapped_twice():
    # So cong thuc da co ngoac "(3.8)", nen "(@eq:x)" phai bo ngoac ngoai de khong in thanh "((3.8))"
    blocks = parse("theo độ phức tạp (@eq:cost), còn (xem @eq:sum) và (@tbl:t).")
    assert blocks[0].inlines == [
        Text("theo độ phức tạp "), XRef("eq:cost"), Text(", còn (xem "), XRef("eq:sum"),
        Text(") và ("), XRef("tbl:t"), Text(")."),
    ]


def test_paragraph_joins_lines_and_reads_style():
    blocks = parse("Dòng một\ndòng hai *nghiêng* và `mã`. {.right}\n\nĐoạn [@a; @b].")
    assert blocks[0] == Paragraph(
        inlines=[Text("Dòng một dòng hai "), Italic("nghiêng"), Text(" và "), Code("mã"), Text(".")],
        style="right")
    assert blocks[1].inlines == [Text("Đoạn "), Cite(["a", "b"]), Text(".")]


def test_table_with_caption():
    text = (
        "Table: Bảng ví dụ $N = 6$ {#tbl:toy widths=2,8 font=11}\n"
        "| TID | Sản phẩm |\n"
        "|:---|---|\n"
        "| T1 | Sữa, Bánh mì<br>Bơ |\n"
        "| T2 | a \\| b |\n"
    )
    (table,) = parse(text)
    assert isinstance(table, Table)
    assert table.caption == [Text("Bảng ví dụ "), Math("N = 6")]
    assert table.label == "tbl:toy"
    assert table.widths == [2.0, 8.0]
    assert table.font_size == 11.0
    assert table.header == [[Text("TID")], [Text("Sản phẩm")]]
    assert table.rows[0] == [[Text("T1")], [Text("Sữa, Bánh mì"), LineBreak(), Text("Bơ")]]
    assert table.rows[1] == [[Text("T2")], [Text("a | b")]]


def test_table_without_caption():
    (table,) = parse("| Viết tắt | Nghĩa |\n|---|---|\n| MBA | Market Basket Analysis |\n")
    assert table.caption is None and table.label is None
    assert len(table.rows) == 1


def test_figure():
    (fig,) = parse("![Lưu đồ Apriori](report/assets/a.png){#fig:apriori width=14}")
    assert fig == Figure(path=Path("report/assets/a.png"), caption=[Text("Lưu đồ Apriori")],
                         label="fig:apriori", width_cm=14.0)


def test_display_equation_latex_and_teacher():
    blocks = parse("$$ a = b + c $$ {#eq:sum}\n\n$$\n\\frac{1}{2}\n+ x\n$$\n\n$$ teacher:2.5 $$ {#eq:conf}")
    assert blocks == [
        Equation(latex="a = b + c", teacher_ref=None, label="eq:sum"),
        Equation(latex="\\frac{1}{2}\n+ x", teacher_ref=None, label=None),
        Equation(latex=None, teacher_ref="2.5", label="eq:conf"),
    ]


def test_equation_size_attribute():
    (eq,) = parse("$$ teacher:2.14 $$ {#eq:gen size=11.5}")
    assert eq.teacher_ref == "2.14" and eq.label == "eq:gen" and eq.size == 11.5


def test_algorithm_block():
    text = (
        '::: algorithm {#algo:apriori title="Apriori"}\n'
        "**Đầu vào:** $D$, min_support\n"
        "1: $L_1 \\gets \\{\\}$\n"
        "    2: lặp\n"
        ":::\n"
    )
    (algo,) = parse(text)
    assert isinstance(algo, Algorithm)
    assert algo.title == "Apriori" and algo.label == "algo:apriori"
    assert algo.lines[0].indent == 0
    assert algo.lines[0].inlines == [Bold("Đầu vào:"), Text(" "), Math("D"), Text(", min_support")]
    assert algo.lines[1].inlines == [Text("1: "), Math(r"L_1 \gets \{\}")]
    assert algo.lines[2].indent == 4 and algo.lines[2].inlines == [Text("2: lặp")]


def test_code_block():
    text = "Code: Hàm gợi ý {#code:rec}\n```js\nconst a = 1;\n\n// **không** phân tích\n```\n"
    (code,) = parse(text)
    assert code == CodeBlock(lang="js", text="const a = 1;\n\n// **không** phân tích",
                             caption=[Text("Hàm gợi ý")], label="code:rec")


def test_lists():
    blocks = parse("- Một $x$\n- Hai\n\n1. Đầu\n2. Sau\n")
    assert blocks == [
        ListBlock(ordered=False, items=[[Text("Một "), Math("x")], [Text("Hai")]]),
        ListBlock(ordered=True, items=[[Text("Đầu")], [Text("Sau")]]),
    ]


def test_include_directive(tmp_path):
    part = tmp_path / "results" / "t.md"
    part.parent.mkdir(parents=True)
    part.write_text("Table: Kết quả {#tbl:res}\n| a | b |\n|---|---|\n| 1 | {{val: e1.speed}} |\n", encoding="utf-8")
    blocks = parse("Trước.\n\n{{include: results/t.md}}\n\nSau.", values={"e1": {"speed": "5,02"}}, base_dir=tmp_path)
    assert isinstance(blocks[1], Table) and blocks[1].rows == [[[Text("1")], [Text("5,02")]]]
    assert blocks[2].inlines == [Text("Sau.")]


def test_include_missing_file_raises_unless_draft(tmp_path):
    with pytest.raises(FileNotFoundError):
        parse("{{include: none.md}}", base_dir=tmp_path)
    (para,) = parse("{{include: none.md}}", base_dir=tmp_path, draft=True)
    assert para.inlines == [Text("[Chờ kết quả thực nghiệm: none.md]")]


def test_value_placeholder_missing_key_raises():
    with pytest.raises(KeyError, match="e4.hybrid.ndcg10"):
        parse("NDCG@10 đạt {{val: e4.hybrid.ndcg10}}.", values={"e4": {}})
    (para,) = parse("NDCG@10 đạt {{val: e4.hybrid.ndcg10}}.", values={}, draft=True)
    assert para.inlines == [Text("NDCG@10 đạt [..].")]


def test_pagebreak_comment_and_directive():
    blocks = parse("<!-- ghi chú -->\n\\pagebreak\n\n{{toc}}\n\n{{list-of-figures}}")
    assert blocks == [PageBreak(), Directive(name="toc"), Directive(name="list-of-figures")]
