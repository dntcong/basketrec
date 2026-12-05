# Ghi cac khoi (Block) ra file .docx, dung file gop y goc lam mau dinh dang.
from __future__ import annotations

import copy
import io
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from report.tools.citations import format_ieee
from report.tools.math_omml import latex_to_omml
from report.tools.mdparse import (
    Algorithm, Bold, Cite, Code, CodeBlock, Directive, Equation, Figure, Heading,
    Italic, LineBreak, ListBlock, Math, PageBreak, Paragraph, Table, Text, XRef,
    parse_inlines,
)

# Kich thuoc trang A4 va le (twip = 1/20 point; 1 cm = 567 twip)
PAGE_W, PAGE_H = Cm(21.0), Cm(29.7)
MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B = Cm(3.0), Cm(2.0), Cm(2.5), Cm(2.5)
TEXT_WIDTH_CM = 16.0
TAB_CENTER, TAB_RIGHT = 4535, 9071
FONT = "Times New Roman"
MONO = "Consolas"
HEADER_SHADE = "D9D9D9"
CODE_SHADE = "F2F2F2"
KEEP_TOGETHER_MAX_LINES = 45   # khoi ma, thuat toan ngan hon muc nay khong bi tach qua trang
DEFAULT_FIG_WIDTH_CM = 15.0
SECT_SUCCESSORS = ("w:cols", "w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg",
                   "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid",
                   "w:printerSettings", "w:sectPrChange")
STYLE_BY_PARA = {None: "Normal", "right": "Body Right", "center": "Body Center",
                 "noindent": "Body No Indent", "small": "Body Small", "dotline": "Dotted Line"}


def _el(tag: str, **attrs) -> OxmlElement:
    el = OxmlElement(tag)
    for key, value in attrs.items():
        el.set(qn(key), str(value))
    return el


class DocxWriter:
    """Dung tai lieu .docx tu danh sach khoi da phan tich."""

    def __init__(self, template: Path, registry, citations, teacher_eqs: dict, meta: dict,
                 base_dir: Path, draft: bool = False):
        self.doc = Document(str(template))
        self.template = template
        self.registry = registry
        self.citations = citations
        self.teacher_eqs = teacher_eqs
        self.meta = meta
        self.base_dir = base_dir
        self.draft = draft
        self.manifest: list[list[str]] = []
        self.stats = {"figures": 0, "tables": 0, "equations": 0, "references": 0}
        self._section_kind = "cover"
        self._clear_body()
        self._setup_page(self.doc.sections[0])
        self._setup_styles()
        self._bullet_num, self._decimal_abstract = self._setup_numbering()

    # ---------- Chuan bi mau ----------

    def _clear_body(self) -> None:
        body = self.doc.element.body
        for child in list(body):
            if child.tag != qn("w:sectPr"):
                body.remove(child)
        sect = body.find(qn("w:sectPr"))
        for ref in sect.findall(qn("w:headerReference")) + sect.findall(qn("w:footerReference")):
            sect.remove(ref)
        for tag in ("w:pgNumType", "w:titlePg"):
            node = sect.find(qn(tag))
            if node is not None:
                sect.remove(node)

    @staticmethod
    def _setup_page(section) -> None:
        section.page_width, section.page_height = PAGE_W, PAGE_H
        section.left_margin, section.right_margin = MARGIN_L, MARGIN_R
        section.top_margin, section.bottom_margin = MARGIN_T, MARGIN_B
        section.header_distance = section.footer_distance = Cm(1.25)

    def _style(self, name: str, base: str = "Normal"):
        styles = self.doc.styles
        try:
            return styles[name]
        except KeyError:
            style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            style.base_style = styles[base]
            style.quick_style = True
            return style

    @staticmethod
    def _outline(style, level: int) -> None:
        ppr = style.element.get_or_add_pPr()
        node = ppr.find(qn("w:outlineLvl"))
        if node is None:
            node = _el("w:outlineLvl")
            ppr.append(node)
        node.set(qn("w:val"), str(level))

    @staticmethod
    def _tabs(style, stops) -> None:
        ppr = style.element.get_or_add_pPr()
        old = ppr.find(qn("w:tabs"))
        if old is not None:
            ppr.remove(old)
        tabs = _el("w:tabs")
        for kind, pos, leader in stops:
            tab = _el("w:tab", **{"w:val": kind, "w:pos": pos})
            if leader:
                tab.set(qn("w:leader"), leader)
            tabs.append(tab)
        ppr.insert(0, tabs)

    def _setup_styles(self) -> None:
        def fmt(style, size=None, bold=None, italic=None, align=None, first=None, before=None,
                after=None, line=None, keep_next=None, break_before=None, left=None, font=None):
            pf, f = style.paragraph_format, style.font
            if size is not None:
                f.size = Pt(size)
            if bold is not None:
                f.bold = bold
            if italic is not None:
                f.italic = italic
            if font is not None:
                f.name = font
                rpr = style.element.get_or_add_rPr()
                fonts = rpr.find(qn("w:rFonts"))
                fonts.set(qn("w:cs"), font)
                fonts.set(qn("w:eastAsia"), font)
            if align is not None:
                pf.alignment = align
            if first is not None:
                pf.first_line_indent = Cm(first)
            if left is not None:
                pf.left_indent = Cm(left)
            if before is not None:
                pf.space_before = Pt(before)
            if after is not None:
                pf.space_after = Pt(after)
            if line is not None:
                pf.line_spacing = line
            if keep_next is not None:
                pf.keep_with_next = keep_next
            if break_before is not None:
                pf.page_break_before = break_before

        center, left, right, just = (WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                                     WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.JUSTIFY)
        styles = self.doc.styles
        fmt(styles["Heading 1"], size=14, align=center, before=0, after=12, break_before=True)
        fmt(styles["Heading 2"], size=13, before=6, after=4, keep_next=True)
        fmt(styles["Heading 3"], size=13, italic=True, before=6, after=3, keep_next=True)

        fh = self._style("Front Heading")
        fmt(fh, size=14, bold=True, align=center, first=0, before=0, after=12, keep_next=True, break_before=True)
        self._outline(fh, 0)
        ah = self._style("Appendix Heading")
        fmt(ah, size=13, bold=True, align=left, first=0, before=6, after=4, keep_next=True)
        self._outline(ah, 1)
        fmt(self._style("Contents Title"), size=14, bold=True, align=center, first=0, before=0,
            after=12, break_before=True)
        fmt(self._style("Body Right"), align=right, first=0)
        fmt(self._style("Body Center"), align=center, first=0)
        fmt(self._style("Body No Indent"), first=0)
        fmt(self._style("Body Small"), size=12, first=0)
        dotted = self._style("Dotted Line")
        fmt(dotted, first=0, align=left, after=2)
        self._tabs(dotted, [("right", TAB_RIGHT, "dot")])
        fmt(self._style("Figure Paragraph"), align=center, first=0, before=6, after=0, line=1.0, keep_next=True)
        fmt(self._style("Caption Figure"), size=12, align=center, first=0, before=3, after=10, line=1.15)
        fmt(self._style("Caption Table"), size=12, align=center, first=0, before=8, after=3, line=1.15,
            keep_next=True)
        fmt(self._style("Caption Algorithm"), size=12, align=left, first=0, before=8, after=3, line=1.15,
            keep_next=True)
        eq = self._style("Equation")
        fmt(eq, first=0, align=left, before=3, after=3)
        self._tabs(eq, [("center", TAB_CENTER, None), ("right", TAB_RIGHT, None)])
        fmt(self._style("Table Text"), size=12, first=0, align=left, before=1, after=1, line=1.1)
        fmt(self._style("Algorithm Line"), size=12, first=0, align=left, before=0, after=0, line=1.15)
        fmt(self._style("Code Line"), size=9.5, font=MONO, first=0, align=left, before=0, after=0, line=1.0)
        fmt(self._style("Reference Item"), first=-0.8, left=0.8, align=just, after=4)
        fmt(self._style("Cover Line"), first=0, align=center, before=0, after=0, line=1.3)
        for name in ("toc 1", "toc 2", "toc 3"):
            self._tabs(styles[name], [("right", TAB_RIGHT, "dot")])
            styles[name].paragraph_format.first_line_indent = Cm(0)
        styles["toc 1"].font.bold = True

    def _setup_numbering(self):
        numbering = self.doc.part.numbering_part.element
        abstract_ids = [int(a.get(qn("w:abstractNumId"))) for a in numbering.findall(qn("w:abstractNum"))]
        self._next_abstract = max(abstract_ids, default=0) + 1
        num_ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
        self._next_num = max(num_ids, default=0) + 1
        bullet_abs = self._add_abstract(numbering, "bullet", "–")
        decimal_abs = self._add_abstract(numbering, "decimal", "%1.")
        return self._add_num(numbering, bullet_abs, restart=False), decimal_abs

    def _add_abstract(self, numbering, fmt_name: str, text: str) -> int:
        aid = self._next_abstract
        self._next_abstract += 1
        abstract = _el("w:abstractNum", **{"w:abstractNumId": aid})
        abstract.append(_el("w:multiLevelType", **{"w:val": "singleLevel"}))
        lvl = _el("w:lvl", **{"w:ilvl": 0})
        lvl.append(_el("w:start", **{"w:val": 1}))
        lvl.append(_el("w:numFmt", **{"w:val": fmt_name}))
        lvl.append(_el("w:lvlText", **{"w:val": text}))
        lvl.append(_el("w:lvlJc", **{"w:val": "left"}))
        ppr = _el("w:pPr")
        ppr.append(_el("w:ind", **{"w:left": 720, "w:hanging": 360}))
        lvl.append(ppr)
        rpr = _el("w:rPr")
        rpr.append(_el("w:rFonts", **{"w:ascii": FONT, "w:hAnsi": FONT, "w:hint": "default"}))
        lvl.append(rpr)
        abstract.append(lvl)
        first_num = numbering.find(qn("w:num"))
        if first_num is not None:
            first_num.addprevious(abstract)
        else:
            numbering.append(abstract)
        return aid

    def _add_num(self, numbering, abstract_id: int, restart: bool) -> int:
        nid = self._next_num
        self._next_num += 1
        num = _el("w:num", **{"w:numId": nid})
        num.append(_el("w:abstractNumId", **{"w:val": abstract_id}))
        if restart:
            override = _el("w:lvlOverride", **{"w:ilvl": 0})
            override.append(_el("w:startOverride", **{"w:val": 1}))
            num.append(override)
        numbering.append(num)
        return nid

    # ---------- Tien ich ghi run, truong ----------

    @staticmethod
    def _run(paragraph, text: str = "", bold=False, italic=False, size=None, font=None):
        run = paragraph.add_run(text)
        if bold:
            run.bold = True
        if italic:
            run.italic = True
        if size:
            run.font.size = Pt(size)
        if font:
            run.font.name = font
            run._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), font)
        return run

    def _field(self, paragraph, instr: str, result: str, **fmt) -> None:
        """Truong Word dang day du: begin, instrText, separate, ket qua, end."""
        begin = self._run(paragraph, **fmt)
        begin._r.append(_el("w:fldChar", **{"w:fldCharType": "begin"}))
        code = self._run(paragraph, **fmt)
        instr_el = _el("w:instrText")
        instr_el.set(qn("xml:space"), "preserve")
        instr_el.text = f" {instr} "
        code._r.append(instr_el)
        sep = self._run(paragraph, **fmt)
        sep._r.append(_el("w:fldChar", **{"w:fldCharType": "separate"}))
        self._run(paragraph, result, **fmt)
        end = self._run(paragraph, **fmt)
        end._r.append(_el("w:fldChar", **{"w:fldCharType": "end"}))

    def _inlines(self, paragraph, inlines, size=None, bold=False, italic=False) -> None:
        for tok in inlines:
            if isinstance(tok, Text):
                self._run(paragraph, tok.text, bold=bold, italic=italic, size=size)
            elif isinstance(tok, Bold):
                self._run(paragraph, tok.text, bold=True, italic=italic, size=size)
            elif isinstance(tok, Italic):
                self._run(paragraph, tok.text, bold=bold, italic=True, size=size)
            elif isinstance(tok, Code):
                self._run(paragraph, tok.text, size=(size or 13) - 1.5, font=MONO)
            elif isinstance(tok, Math):
                paragraph._p.append(latex_to_omml(tok.latex))
            elif isinstance(tok, Cite):
                self._run(paragraph, self.citations.cite(tok.keys), bold=bold, italic=italic, size=size)
            elif isinstance(tok, XRef):
                self._run(paragraph, self._xref(tok.label), bold=bold, italic=italic, size=size)
            elif isinstance(tok, LineBreak):
                self._run(paragraph).add_break()
            else:
                raise TypeError(f"Phần tử nội dòng không hỗ trợ: {tok}")
        if inlines and all(isinstance(tok, Math) for tok in inlines):
            # Doan chi co cong thuc se bi Word hien thi can giua; them khoang trang de giu dang noi dong
            self._run(paragraph, " ", size=size)

    def _xref(self, label: str) -> str:
        try:
            return self.registry.label_text(label)
        except KeyError:
            if self.draft:
                return f"[?{label}]"
            raise

    def _number_parts(self, block) -> tuple[str, str]:
        number = self.registry.number_of(block)
        chapter, _, seq = number.partition(".")
        return chapter, seq

    def _caption_label(self, paragraph, block, word: str, seq_name: str, size: int = 12) -> None:
        """Chu thich 'Hinh 2.3. ' dung STYLEREF + SEQ (phu luc dung chu tinh)."""
        chapter, seq = self._number_parts(block)
        self._run(paragraph, f"{word} ", bold=True, size=size)
        if chapter.isdigit():
            self._field(paragraph, "STYLEREF 1 \\s", chapter, bold=True, size=size)
            self._run(paragraph, ".", bold=True, size=size)
            self._field(paragraph, f"SEQ {seq_name} \\* ARABIC \\s 1", seq, bold=True, size=size)
        else:
            self._run(paragraph, f"{chapter}.{seq}", bold=True, size=size)
        self._run(paragraph, ". ", bold=True, size=size)

    # ---------- Khoi ----------

    def render(self, parts) -> None:
        for blocks in parts:
            for block in blocks:
                self._block(block)

    def _block(self, block) -> None:
        handlers = {
            Heading: self._heading, Paragraph: self._paragraph, ListBlock: self._list,
            Table: self._table, Figure: self._figure, Equation: self._equation,
            Algorithm: self._algorithm, CodeBlock: self._code, PageBreak: self._pagebreak,
            Directive: self._directive,
        }
        handlers[type(block)](block)

    def _heading(self, block: Heading) -> None:
        if block.numbered:
            style = f"Heading {block.level}"
        else:
            style = "Front Heading" if block.level == 1 else "Appendix Heading"
        p = self.doc.add_paragraph(style=style)
        self._inlines(p, parse_inlines(block.text))

    def _paragraph(self, block: Paragraph) -> None:
        p = self.doc.add_paragraph(style=STYLE_BY_PARA.get(block.style, block.style))
        self._inlines(p, block.inlines)
        if block.style == "dotline":
            self._run(p).add_tab()  # dong cham ke den le phai (tab phai co cham dan)

    def _list(self, block: ListBlock) -> None:
        numbering = self.doc.part.numbering_part.element
        num_id = (self._add_num(numbering, self._decimal_abstract, restart=True)
                  if block.ordered else self._bullet_num)
        for item in block.items:
            p = self.doc.add_paragraph(style="List Paragraph")
            p.paragraph_format.first_line_indent = None
            ppr = p._p.get_or_add_pPr()
            numpr = _el("w:numPr")
            numpr.append(_el("w:ilvl", **{"w:val": 0}))
            numpr.append(_el("w:numId", **{"w:val": num_id}))
            ppr.insert(1 if ppr.find(qn("w:pStyle")) is not None else 0, numpr)
            p.paragraph_format.space_after = Pt(2)
            self._inlines(p, item)

    def _figure(self, block: Figure) -> None:
        path = self.base_dir / block.path
        p = self.doc.add_paragraph(style="Figure Paragraph")
        if path.exists():
            width = min(block.width_cm or DEFAULT_FIG_WIDTH_CM, TEXT_WIDTH_CM)
            p.add_run().add_picture(str(path), width=Cm(width))
        elif self.draft:
            self._run(p, f"[Thiếu hình: {block.path}]", italic=True)
        else:
            raise FileNotFoundError(f"Không tìm thấy hình: {path}")
        cap = self.doc.add_paragraph(style="Caption Figure")
        self._caption_label(cap, block, "Hình", "Hình")
        self._inlines(cap, block.caption, size=12)
        self.manifest.append(["fig", self.registry.number_of(block)])
        self.stats["figures"] += 1

    @staticmethod
    def _shade(cell, fill: str) -> None:
        tcpr = cell._tc.get_or_add_tcPr()
        tcpr.append(_el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": fill}))

    def _new_table(self, rows: int, cols: int, widths_cm: list[float]):
        table = self.doc.add_table(rows=rows, cols=cols)
        table.style = self.doc.styles["Table Grid"]
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        for i, width in enumerate(widths_cm):
            table.columns[i].width = Cm(width)
            for cell in table.columns[i].cells:
                cell.width = Cm(width)
        return table

    def _table(self, block: Table) -> None:
        cols = len(block.header)
        weights = block.widths or [1.0] * cols
        if len(weights) != cols:
            raise ValueError(f"Số cột độ rộng không khớp bảng: {block.label}")
        total = sum(weights)
        widths = [TEXT_WIDTH_CM * w / total for w in weights]
        size = block.font_size or 12
        if block.caption is not None:
            cap = self.doc.add_paragraph(style="Caption Table")
            self._caption_label(cap, block, "Bảng", "Bảng")
            self._inlines(cap, block.caption, size=12)
            self.manifest.append(["tbl", self.registry.number_of(block)])
            self.stats["tables"] += 1
        table = self._new_table(1 + len(block.rows), cols, widths)
        for r_index, row in enumerate([block.header] + block.rows):
            tr = table.rows[r_index]
            trpr = tr._tr.get_or_add_trPr()
            trpr.append(_el("w:cantSplit"))
            if r_index == 0:
                trpr.append(_el("w:tblHeader"))
            if len(row) != cols:
                raise ValueError(f"Hàng {r_index} của bảng {block.label} có {len(row)} ô, cần {cols}")
            for c_index, inlines in enumerate(row):
                cell = tr.cells[c_index]
                p = cell.paragraphs[0]
                p.style = self.doc.styles["Table Text"]
                if r_index == 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    self._shade(cell, HEADER_SHADE)
                self._inlines(p, inlines, size=size, bold=(r_index == 0))
        self.doc.add_paragraph(style="Body No Indent").paragraph_format.space_after = Pt(0)

    def _equation(self, block: Equation) -> None:
        if block.teacher_ref:
            if block.teacher_ref not in self.teacher_eqs:
                raise KeyError(f"Không có công thức của cô số {block.teacher_ref}")
            omath = copy.deepcopy(self.teacher_eqs[block.teacher_ref])
        else:
            omath = latex_to_omml(block.latex)
        if block.size:
            self._resize_math(omath, block.size)
        p = self.doc.add_paragraph(style="Equation")
        self._run(p).add_tab()
        p._p.append(omath)
        self._run(p).add_tab()
        chapter, seq = self._number_parts(block)
        self._run(p, "(")
        self._field(p, "STYLEREF 1 \\s", chapter)
        self._run(p, ".")
        self._field(p, "SEQ Equation \\* ARABIC \\s 1", seq)
        self._run(p, ")")
        self.manifest.append(["eq", self.registry.number_of(block)])
        self.stats["equations"] += 1

    @staticmethod
    def _resize_math(omath, size_pt: float) -> None:
        """Dat co chu cho moi m:r cua cong thuc (w:rPr nam sau m:rPr, truoc m:t)."""
        half_points = str(int(round(size_pt * 2)))
        for run in omath.iter(qn("m:r")):
            rpr = run.find(qn("w:rPr"))
            if rpr is None:
                rpr = _el("w:rPr")
                mrpr = run.find(qn("m:rPr"))
                if mrpr is not None:
                    mrpr.addnext(rpr)
                else:
                    run.insert(0, rpr)
            for tag in ("w:sz", "w:szCs"):
                node = rpr.find(qn(tag))
                if node is None:
                    node = _el(tag)
                    rpr.append(node)
                node.set(qn("w:val"), half_points)

    def _boxed(self, fill: str | None, keep_together: bool = False):
        table = self._new_table(1, 1, [TEXT_WIDTH_CM])
        cell = table.rows[0].cells[0]
        if fill:
            self._shade(cell, fill)
        if keep_together:
            # Dong bang khong tach qua trang: ca khoi cung chu thich sang trang moi neu khong du cho
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        return cell

    def _algorithm(self, block: Algorithm) -> None:
        cap = self.doc.add_paragraph(style="Caption Algorithm")
        self._run(cap, f"Thuật toán {self.registry.number_of(block)}. ", bold=True, size=12)
        self._run(cap, block.title, bold=True, size=12)
        cell = self._boxed(None, keep_together=len(block.lines) <= KEEP_TOGETHER_MAX_LINES)
        first = True
        for line in block.lines:
            p = cell.paragraphs[0] if first else cell.add_paragraph()
            first = False
            p.style = self.doc.styles["Algorithm Line"]
            p.paragraph_format.left_indent = Cm(0.15 * line.indent)
            self._inlines(p, line.inlines, size=12)
        self.doc.add_paragraph(style="Body No Indent").paragraph_format.space_after = Pt(0)

    def _code(self, block: CodeBlock) -> None:
        if block.caption is not None:
            cap = self.doc.add_paragraph(style="Caption Algorithm")
            self._run(cap, f"Đoạn mã {self.registry.number_of(block)}. ", bold=True, size=12)
            self._inlines(cap, block.caption, size=12)
        lines = block.text.split("\n")
        cell = self._boxed(CODE_SHADE, keep_together=len(lines) <= KEEP_TOGETHER_MAX_LINES)
        for i, line in enumerate(lines):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            p.style = self.doc.styles["Code Line"]
            if line:
                self._run(p, line)
        self.doc.add_paragraph(style="Body No Indent").paragraph_format.space_after = Pt(0)

    def _pagebreak(self, block: PageBreak) -> None:
        p = self.doc.add_paragraph(style="Body No Indent")
        self._run(p).add_break(WD_BREAK.PAGE)

    # ---------- Chi thi ----------

    def _directive(self, block: Directive) -> None:
        name, value = block.name, block.args.get("value")
        if name == "toc":
            self.doc.add_paragraph("MỤC LỤC", style="Contents Title")
            self._field(self.doc.add_paragraph(style="Body No Indent"), 'TOC \\o "1-3" \\h \\z \\u',
                        "Mục lục được cập nhật bằng Word.")
        elif name == "list-of-figures":
            self._field(self.doc.add_paragraph(style="Body No Indent"), 'TOC \\h \\z \\t "Caption Figure,1"',
                        "Danh mục hình được cập nhật bằng Word.")
        elif name == "list-of-tables":
            self._field(self.doc.add_paragraph(style="Body No Indent"), 'TOC \\h \\z \\t "Caption Table,1"',
                        "Danh mục bảng được cập nhật bằng Word.")
        elif name == "references":
            for n, ref in enumerate(self.citations.ordered(), start=1):
                p = self.doc.add_paragraph(style="Reference Item")
                self._inlines(p, parse_inlines(format_ieee(ref, n)))
                self.stats["references"] += 1
        elif name == "cover":
            self._cover(value)
        elif name == "section":
            self._section(value)
        else:
            raise ValueError(f"Chỉ thị không hỗ trợ: {name}")

    def _section(self, kind: str) -> None:
        if kind not in ("front", "main"):
            raise ValueError(f"Loại section không hỗ trợ: {kind}")
        section = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._setup_page(section)
        sect = section._sectPr
        if kind == "front":
            section.header.is_linked_to_previous = False
            hp = section.header.paragraphs[0]
            hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self._run(hp, self.meta.get("header_text", ""), italic=True, size=12)
            section.footer.is_linked_to_previous = False
            fp = section.footer.paragraphs[0]
            fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self._field(fp, "PAGE", "i", size=12)
        for old in sect.findall(qn("w:pgNumType")):
            sect.remove(old)  # add_section sao chep sectPr cu, bo kieu so trang cu
        page_num = _el("w:pgNumType", **{"w:fmt": "lowerRoman" if kind == "front" else "decimal",
                                         "w:start": 1})
        for tag in SECT_SUCCESSORS:
            node = sect.find(qn(tag))
            if node is not None:
                node.addprevious(page_num)
                break
        else:
            sect.append(page_num)
        self._section_kind = kind

    def _logo_bytes(self) -> bytes:
        with zipfile.ZipFile(self.template) as zf:
            return zf.read("word/media/image1.png")

    def _cover_line(self, text: str, size: float = 13, bold: bool = True, before: float = 0,
                    after: float = 0, italic: bool = False) -> None:
        p = self.doc.add_paragraph(style="Cover Line")
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        self._run(p, text, bold=bold, italic=italic, size=size)

    def _cover(self, which: str) -> None:
        m = self.meta
        en = which == "sub"
        if which not in ("main", "sub"):
            raise ValueError(f"Loại bìa không hỗ trợ: {which}")
        if not en:
            self._cover_line(m["ministry"])
        self._cover_line(m["university_en"] if en else m["university"])
        self._cover_line(m["faculty_en"] if en else m["faculty"])
        logo = self.doc.add_paragraph(style="Cover Line")
        logo.paragraph_format.space_before = Pt(18)
        logo.add_run().add_picture(io.BytesIO(self._logo_bytes()), width=Cm(7.5))
        self._cover_line(m["thesis_label_en"] if en else m["thesis_label_vi"], size=16, before=30)
        for student in m["students"]:
            name = student["name_en"] if en else student["name"]
            sid = f"Student ID: {student['student_id']}" if en else f"MSSV: {student['student_id']}"
            self._cover_line(f"{name} – {sid}", size=13, before=12 if student is m["students"][0] else 2)
        self._cover_line(f"Class: {m['class_name']}" if en else f"Lớp: {m['class_name']}", size=13,
                         bold=False, before=2)
        self._cover_line(m["title_en"] if en else m["title_vi"], size=17, before=36, after=12)
        self._cover_line(f"Major: {m['major_en']}" if en else f"Ngành: {m['major_vi']}", size=13,
                         bold=False, before=6)
        self._cover_line(f"Supervisor: {m['supervisor_en']}" if en else f"Giảng viên hướng dẫn: {m['supervisor_vi']}",
                         size=13, bold=False, before=24)
        self._cover_line(m["place_date_en"] if en else m["place_date_vi"], size=13, before=60)

    # ---------- Luu ----------

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(out_path))
