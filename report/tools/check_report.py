# Kiem tra bao cao sau khi dung va cap nhat bang Word.
# Cach dung: python -m report.tools.check_report --docx X.docx --pdf X.pdf --manifest report/build/report.manifest.json --min-pages 80
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import docx

LEFTOVER_MARKERS = ("Cô góp ý", "Gợi ý viết lại", "[Chờ kết quả", "[Thiếu hình", "[?")
FIELD_ERRORS = ("Error!", "Lỗi!")
ALLOWED_PLACEHOLDER_RE = re.compile(r"MSSV|Lớp|Student ID|Class")
CAPTION_RE = {"Caption Figure": ("fig", re.compile(r"^Hình (\d+\.\d+|[A-Z]\.\d+)\. ")),
              "Caption Table": ("tbl", re.compile(r"^Bảng (\d+\.\d+|[A-Z]\.\d+)\. "))}
EQ_RE = re.compile(r"\((\d+\.\d+)\)\s*$")
SKIP_STYLES = {"Caption Figure", "Caption Table", "toc 1", "toc 2", "toc 3", "Reference Item"}


def _paragraphs(document):
    """Moi doan van, ke ca trong o bang."""
    yield from document.paragraphs
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from cell.paragraphs


def text_problems(docx_path: Path) -> list[str]:
    problems = []
    for p in _paragraphs(docx.Document(str(docx_path))):
        text = p.text
        for marker in LEFTOVER_MARKERS:
            if marker in text:
                problems.append(f"Còn dấu vết '{marker}': {text[:90]}")
        for marker in FIELD_ERRORS:
            if marker in text:
                problems.append(f"Lỗi trường Word: {text[:90]}")
        if "[..]" in text and not ALLOWED_PLACEHOLDER_RE.search(text):
            problems.append(f"Còn [..] chưa điền: {text[:90]}")
    return problems


def caption_numbers(docx_path: Path) -> list[list[str]]:
    """Doc so thu tu hinh, bang, cong thuc theo thu tu xuat hien (sau khi Word cap nhat)."""
    out = []
    for p in docx.Document(str(docx_path)).paragraphs:
        style = p.style.name
        if style in CAPTION_RE:
            kind, pattern = CAPTION_RE[style]
            m = pattern.match(p.text)
            out.append([kind, m.group(1) if m else f"?{p.text[:30]}"])
        elif style == "Equation":
            m = EQ_RE.search(p.text)
            out.append(["eq", m.group(1) if m else f"?{p.text[:30]}"])
    return out


def reference_problems(docx_path: Path, numbers: list[list[str]], n_refs: int) -> list[str]:
    """Moi hinh, bang deu duoc nhac toi trong van ban; moi tai lieu [k] deu duoc trich."""
    document = docx.Document(str(docx_path))
    body = "\n".join(p.text for p in _paragraphs(document) if p.style.name not in SKIP_STYLES)
    problems = []
    for kind, number in numbers:
        word = {"fig": "Hình", "tbl": "Bảng"}.get(kind)
        if word and not re.search(rf"{word} {re.escape(number)}(?![\d])", body):
            problems.append(f"{word} {number} không được nhắc tới trong văn bản")
    for k in range(1, n_refs + 1):
        if not re.search(rf"\[{k}\]", body) and not _in_range(body, k):
            problems.append(f"Tài liệu [{k}] không được trích trong văn bản")
    return problems


def _in_range(body: str, k: int) -> bool:
    for a, b in re.findall(r"\[(\d+)\]–\[(\d+)\]", body):
        if int(a) <= k <= int(b):
            return True
    return False


def page_count(pdf_path: Path) -> int:
    import pymupdf
    with pymupdf.open(str(pdf_path)) as pdf:
        return pdf.page_count


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mac dinh cp1252
    parser = argparse.ArgumentParser(description="Kiểm tra báo cáo khóa luận")
    parser.add_argument("--docx", type=Path, required=True)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--min-pages", type=int, default=0)
    args = parser.parse_args(argv)

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    problems = text_problems(args.docx)
    actual = caption_numbers(args.docx)
    if actual != manifest["numbers"]:
        diff = [(a, b) for a, b in zip(actual, manifest["numbers"]) if a != b][:5]
        problems.append(f"Số thứ tự sau khi Word cập nhật lệch với trình dựng: {diff} "
                        f"(Word {len(actual)}, trình dựng {len(manifest['numbers'])})")
    problems += reference_problems(args.docx, manifest["numbers"], manifest["stats"]["references"])
    pages = page_count(args.pdf) if args.pdf else None
    if args.min_pages and (pages or 0) < args.min_pages:
        problems.append(f"Số trang {pages} < {args.min_pages}")

    summary = {"pages": pages, **manifest["stats"], "problems": len(problems)}
    print(json.dumps(summary, ensure_ascii=False))
    for problem in problems:
        print("-", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
