# Dung bao cao .docx tu cac tep Markdown trong report/src.
# Cach dung: python -m report.tools.build_report --src report/src --out report/build/report.docx [--draft]
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from report.tools.citations import CitationRegistry
from report.tools.docx_writer import DocxWriter
from report.tools.math_omml import load_teacher_equations
from report.tools.mdparse import (
    Algorithm, Cite, CodeBlock, Figure, Heading, ListBlock, Paragraph, Table,
    parse_inlines, parse_markdown,
)
from report.tools.numbering import assign_numbers

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TEMPLATE = ROOT / "37_BaoCaoKhoaLuan_TanCuong_ThanhCong_GopY_GVHD.docx"
DEFAULT_RESULTS = ROOT / "experiments" / "results" / "summary.json"


def _inline_lists(block):
    """Cac danh sach phan tu noi dong cua mot khoi, theo thu tu doc."""
    if isinstance(block, Heading):
        yield parse_inlines(block.text)
    elif isinstance(block, Paragraph):
        yield block.inlines
    elif isinstance(block, ListBlock):
        yield from block.items
    elif isinstance(block, Table):
        if block.caption:
            yield block.caption
        for row in [block.header] + block.rows:
            yield from row
    elif isinstance(block, Figure):
        yield block.caption
    elif isinstance(block, Algorithm):
        for line in block.lines:
            yield line.inlines
    elif isinstance(block, CodeBlock) and block.caption:
        yield block.caption


def _prepass_citations(parts, citations: CitationRegistry) -> None:
    # Danh so trich dan theo thu tu xuat hien truoc khi ghi, de danh muc tai lieu dung thu tu
    for blocks in parts:
        for block in blocks:
            for inlines in _inline_lists(block):
                for tok in inlines:
                    if isinstance(tok, Cite):
                        citations.cite(tok.keys)


def _load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build(src_dir: Path, out_path: Path, base_dir: Path = ROOT, template: Path = DEFAULT_TEMPLATE,
          draft: bool = False, results_json: Path | None = DEFAULT_RESULTS) -> dict:
    meta = _load_yaml(src_dir / "metadata.yaml")
    files = _load_yaml(src_dir / "order.yaml")["files"]
    refs = {r["id"]: r for r in _load_yaml(src_dir / "references.yaml")["references"]}
    values = {"meta": meta}
    if results_json and Path(results_json).exists():
        values.update(json.loads(Path(results_json).read_text(encoding="utf-8")))

    parts = [parse_markdown((src_dir / name).read_text(encoding="utf-8"), base_dir, values, draft)
             for name in files]
    registry = assign_numbers(parts)
    citations = CitationRegistry(refs)
    _prepass_citations(parts, citations)
    if not draft:
        citations.check_all_cited()

    writer = DocxWriter(template, registry, citations, load_teacher_equations(template), meta, base_dir, draft)
    writer.render(parts)
    writer.save(out_path)
    manifest = {"numbers": writer.manifest, "stats": writer.stats}
    out_path.with_suffix(".manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return writer.stats


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mac dinh cp1252
    parser = argparse.ArgumentParser(description="Dựng báo cáo khóa luận từ Markdown")
    parser.add_argument("--src", type=Path, default=ROOT / "report" / "src")
    parser.add_argument("--out", type=Path, default=ROOT / "report" / "build" / "report.docx")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--draft", action="store_true", help="Cho phép thiếu kết quả thực nghiệm")
    args = parser.parse_args(argv)
    stats = build(args.src, args.out, ROOT, args.template, args.draft, args.results)
    print(json.dumps({"out": str(args.out), **stats}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
