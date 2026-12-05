# Bo phan tich Markdown mo rong dung cho bao cao khoa luan.
# Doc noi dung chuong (.md) va tra ve danh sach khoi (Block) de ghi ra .docx.
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


# ---------- Phan tu noi dong (inline) ----------

@dataclass(frozen=True)
class Text:
    text: str


@dataclass(frozen=True)
class Bold:
    text: str


@dataclass(frozen=True)
class Italic:
    text: str


@dataclass(frozen=True)
class Code:
    text: str


@dataclass(frozen=True)
class Math:
    latex: str


@dataclass(frozen=True)
class Cite:
    keys: list


@dataclass(frozen=True)
class XRef:
    label: str


@dataclass(frozen=True)
class LineBreak:
    pass


# ---------- Khoi (block) ----------

@dataclass
class Heading:
    level: int
    text: str
    label: str | None = None
    numbered: bool = True


@dataclass
class Paragraph:
    inlines: list
    style: str | None = None


@dataclass
class ListBlock:
    ordered: bool
    items: list


@dataclass
class Table:
    caption: list | None
    label: str | None
    header: list
    rows: list
    widths: list | None = None
    font_size: float | None = None


@dataclass
class Figure:
    path: Path
    caption: list
    label: str | None = None
    width_cm: float | None = None


@dataclass
class Equation:
    latex: str | None
    teacher_ref: str | None
    label: str | None = None
    size: float | None = None  # co chu rieng (pt) cho cong thuc qua dai


@dataclass
class AlgoLine:
    indent: int
    inlines: list


@dataclass
class Algorithm:
    title: str
    label: str | None
    lines: list


@dataclass
class CodeBlock:
    lang: str
    text: str
    caption: list | None = None
    label: str | None = None


@dataclass
class PageBreak:
    pass


@dataclass
class Directive:
    name: str
    args: dict = field(default_factory=dict)


# ---------- Bieu thuc chinh quy ----------

INLINE_RE = re.compile(
    r"(?P<cite>\[@[^\]]+\])"
    r"|(?P<math>(?<!\\)\$(?!\$)(?P<math_body>(?:\\\$|[^$])+?)(?<!\\)\$)"
    r"|(?P<bold>\*\*(?P<bold_body>.+?)\*\*)"
    r"|(?P<italic>(?<!\*)\*(?!\*)(?P<italic_body>[^*]+?)\*(?!\*))"
    r"|(?P<code>`(?P<code_body>[^`]+)`)"
    r"|(?P<xref>@(?:fig|tbl|eq|sec|algo|code):[A-Za-z0-9_\-]+)"
    r"|(?P<br><br\s*/?>)"
)
# Tham chieu cong thuc tu in kem ngoac "(3.8)", nen bo cap ngoac bao quanh "(@eq:x)"
EQ_IN_PARENS_RE = re.compile(r"\((@eq:[A-Za-z0-9_\-]+)\)")
VAL_RE = re.compile(r"\{\{\s*val\s*:\s*([A-Za-z0-9_.\-]+)\s*\}\}")
DIRECTIVE_RE = re.compile(r"^\{\{\s*([a-z][\w\-]*)\s*(?::\s*(.*?))?\s*\}\}$")
HEADING_RE = re.compile(r"^(#{1,3})(!?)\s+(.*)$")
FIGURE_RE = re.compile(r"^!\[(.*)\]\((.+?)\)\s*(\{.*\})?\s*$")
EQ_ONE_LINE_RE = re.compile(r"^\$\$(.+?)\$\$\s*(\{.*\})?\s*$")
ATTR_TAIL_RE = re.compile(r"\s*(\{[^{}]*\})\s*$")
STYLE_TAIL_RE = re.compile(r"\s*\{\.([A-Za-z][\w-]*)\}\s*$")
LIST_RE = re.compile(r"^(-|\d+\.)\s+(.*)$")
SEPARATOR_CELL_RE = re.compile(r"^:?-{3,}:?$")
PIPE_SPLIT_RE = re.compile(r"(?<!\\)\|")
LABEL_RE = re.compile(r"#([A-Za-z]+:[\w\-]+)")
KV_RE = re.compile(r'([A-Za-z_][\w\-]*)=("[^"]*"|[^\s}]+)')

DRAFT_INCLUDE_TEXT = "[Chờ kết quả thực nghiệm: {path}]"
DRAFT_VALUE_TEXT = "[..]"


# ---------- Ham tien ich ----------

def _parse_attrs(attr_text: str | None) -> tuple[str | None, dict]:
    """Tach nhan {#label key=value} thanh (label, dict)."""
    if not attr_text:
        return None, {}
    m = LABEL_RE.search(attr_text)
    label = m.group(1) if m else None
    kv = {}
    for key, value in KV_RE.findall(attr_text):
        kv[key] = value[1:-1] if value.startswith('"') else value
    return label, kv


def _split_tail_attrs(text: str) -> tuple[str, str | None]:
    """Tach phan {...} o cuoi dong (neu co)."""
    m = ATTR_TAIL_RE.search(text)
    if m and ("#" in m.group(1) or "=" in m.group(1)):
        return text[: m.start()].rstrip(), m.group(1)
    return text, None


def _lookup(values: dict, key: str):
    node = values
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            raise KeyError(f"Thiếu giá trị: {key}")
        node = node[part]
    return node


def substitute_values(text: str, values: dict, draft: bool) -> str:
    """Thay {{val: a.b.c}} bang gia tri lay tu values."""
    def repl(m):
        try:
            return str(_lookup(values, m.group(1)))
        except KeyError:
            if draft:
                return DRAFT_VALUE_TEXT
            raise
    return VAL_RE.sub(repl, text)


def parse_inlines(text: str) -> list:
    """Tach mot chuoi thanh cac phan tu noi dong."""
    out: list = []
    pos = 0

    def add_text(s: str):
        if not s:
            return
        s = s.replace("\\$", "$")
        if out and isinstance(out[-1], Text):
            out[-1] = Text(out[-1].text + s)
        else:
            out.append(Text(s))

    text = EQ_IN_PARENS_RE.sub(r"\1", text)
    for m in INLINE_RE.finditer(text):
        add_text(text[pos: m.start()])
        kind = m.lastgroup
        if m.group("cite"):
            keys = [k.strip().lstrip("@") for k in m.group("cite")[1:-1].split(";")]
            out.append(Cite([k for k in keys if k]))
        elif m.group("math"):
            out.append(Math(m.group("math_body").replace("\\$", "$").strip()))
        elif m.group("bold"):
            out.append(Bold(m.group("bold_body")))
        elif m.group("italic"):
            out.append(Italic(m.group("italic_body")))
        elif m.group("code"):
            out.append(Code(m.group("code_body")))
        elif m.group("xref"):
            out.append(XRef(m.group("xref")[1:]))
        elif m.group("br"):
            out.append(LineBreak())
        else:  # pragma: no cover - khong xay ra
            raise ValueError(f"Token không rõ: {kind}")
        pos = m.end()
    add_text(text[pos:])
    return out


def _split_row(line: str) -> list[str]:
    parts = PIPE_SPLIT_RE.split(line.strip())
    if parts and parts[0].strip() == "":
        parts = parts[1:]
    if parts and parts[-1].strip() == "":
        parts = parts[:-1]
    return [p.strip().replace("\\|", "|") for p in parts]


def _is_block_start(stripped: str) -> bool:
    return (
        stripped.startswith(("#", "|", "```", "$$", ":::", "![", "Table:", "Code:", "<!--"))
        or stripped == "\\pagebreak"
        or bool(DIRECTIVE_RE.match(stripped))
        or bool(LIST_RE.match(stripped))
    )


# ---------- Phan tich khoi ----------

def parse_markdown(text: str, base_dir: Path, values: dict, draft: bool = False) -> list:
    """Phan tich noi dung Markdown mo rong thanh danh sach khoi."""
    text = substitute_values(text, values, draft)
    lines = text.replace("\r\n", "\n").split("\n")
    blocks: list = []
    pending_table_caption = None
    pending_code_caption = None
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Chu thich HTML: bo qua
        if stripped.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue

        if stripped == "\\pagebreak":
            blocks.append(PageBreak())
            i += 1
            continue

        if stripped.startswith("Table:"):
            body, attrs = _split_tail_attrs(stripped[len("Table:"):].strip())
            label, kv = _parse_attrs(attrs)
            pending_table_caption = (parse_inlines(body), label, kv)
            i += 1
            continue

        if stripped.startswith("Code:"):
            body, attrs = _split_tail_attrs(stripped[len("Code:"):].strip())
            label, _ = _parse_attrs(attrs)
            pending_code_caption = (parse_inlines(body), label)
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            body_lines = []
            while i < n and not lines[i].strip().startswith("```"):
                body_lines.append(lines[i])
                i += 1
            i += 1  # bo dong dong ```
            caption, label = pending_code_caption or (None, None)
            pending_code_caption = None
            blocks.append(CodeBlock(lang=lang, text="\n".join(body_lines), caption=caption, label=label))
            continue

        if stripped.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            if len(rows) < 2 or not all(SEPARATOR_CELL_RE.match(c) for c in rows[1]):
                raise ValueError(f"Bảng thiếu dòng phân cách tiêu đề gần: {rows[0]}")
            header = [parse_inlines(c) for c in rows[0]]
            body = [[parse_inlines(c) for c in r] for r in rows[2:]]
            caption, label, kv = pending_table_caption or (None, None, {})
            pending_table_caption = None
            widths = [float(w) for w in kv["widths"].split(",")] if "widths" in kv else None
            font = float(kv["font"]) if "font" in kv else None
            blocks.append(Table(caption=caption, label=label, header=header, rows=body,
                                widths=widths, font_size=font))
            continue

        m = HEADING_RE.match(stripped)
        if m:
            body, attrs = _split_tail_attrs(m.group(3).strip())
            label, _ = _parse_attrs(attrs)
            blocks.append(Heading(level=len(m.group(1)), text=body, label=label,
                                  numbered=(m.group(2) != "!")))
            i += 1
            continue

        m = FIGURE_RE.match(stripped)
        if m:
            label, kv = _parse_attrs(m.group(3))
            width = float(kv["width"]) if "width" in kv else None
            blocks.append(Figure(path=Path(m.group(2).strip()), caption=parse_inlines(m.group(1)),
                                 label=label, width_cm=width))
            i += 1
            continue

        if stripped.startswith("$$"):
            m = EQ_ONE_LINE_RE.match(stripped)
            if m:
                body, attrs = m.group(1).strip(), m.group(2)
                i += 1
            else:
                i += 1
                body_lines = []
                while i < n and not lines[i].strip().startswith("$$"):
                    body_lines.append(lines[i].rstrip())
                    i += 1
                if i >= n:
                    raise ValueError("Công thức thiếu dấu $$ đóng")
                attrs = lines[i].strip()[2:].strip() or None
                body = "\n".join(body_lines).strip()
                i += 1
            label, kv = _parse_attrs(attrs)
            size = float(kv["size"]) if "size" in kv else None
            if body.startswith("teacher:"):
                blocks.append(Equation(latex=None, teacher_ref=body[len("teacher:"):].strip(), label=label,
                                       size=size))
            else:
                blocks.append(Equation(latex=body, teacher_ref=None, label=label, size=size))
            continue

        if stripped.startswith(":::"):
            header = stripped[3:].strip()
            kind, _, rest = header.partition(" ")
            if kind != "algorithm":
                raise ValueError(f"Khối ::: không hỗ trợ: {kind}")
            label, kv = _parse_attrs(rest)
            i += 1
            algo_lines = []
            while i < n and lines[i].strip() != ":::":
                raw = lines[i].replace("\t", "    ")
                if raw.strip():
                    indent = len(raw) - len(raw.lstrip(" "))
                    algo_lines.append(AlgoLine(indent=indent, inlines=parse_inlines(raw.strip())))
                i += 1
            i += 1  # bo dong :::
            blocks.append(Algorithm(title=kv.get("title", ""), label=label, lines=algo_lines))
            continue

        m = DIRECTIVE_RE.match(stripped)
        if m:
            name, arg = m.group(1), m.group(2)
            if name == "include":
                path = base_dir / arg
                if not path.exists():
                    if draft:
                        blocks.append(Paragraph([Text(DRAFT_INCLUDE_TEXT.format(path=arg))]))
                        i += 1
                        continue
                    raise FileNotFoundError(f"Không tìm thấy tệp nhúng: {path}")
                blocks.extend(parse_markdown(path.read_text(encoding="utf-8"), base_dir, values, draft))
            else:
                blocks.append(Directive(name=name, args={"value": arg} if arg else {}))
            i += 1
            continue

        m = LIST_RE.match(stripped)
        if m:
            ordered = m.group(1) != "-"
            items = []
            while i < n:
                mm = LIST_RE.match(lines[i].strip())
                if not mm or (mm.group(1) != "-") != ordered:
                    break
                items.append(parse_inlines(mm.group(2)))
                i += 1
            blocks.append(ListBlock(ordered=ordered, items=items))
            continue

        # Doan van: gop cac dong lien tiep
        para_lines = [stripped]
        i += 1
        while i < n and lines[i].strip() and not _is_block_start(lines[i].strip()):
            para_lines.append(lines[i].strip())
            i += 1
        joined = " ".join(para_lines)
        style = None
        sm = STYLE_TAIL_RE.search(joined)
        if sm:
            style = sm.group(1)
            joined = joined[: sm.start()]
        blocks.append(Paragraph(inlines=parse_inlines(joined), style=style))

    return blocks
