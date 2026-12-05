# Lap bang doi chieu: moi bang, hinh trong bao cao duoc sinh tu tep hoac o notebook nao (dung cho huong dan su dung).
# Cach dung: python -m report.tools.source_map --out report/build/source_map.md
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

from report.tools.build_report import DEFAULT_RESULTS, ROOT
from report.tools.mdparse import Bold, Code, Figure, Italic, Math, Table, Text, XRef, parse_markdown
from report.tools.numbering import assign_numbers

INCLUDE_RE = re.compile(r"\{\{\s*include\s*:\s*([^}\s]+)\s*\}\}")
TABLE_LABEL_RE = re.compile(r"\{#(tbl:[\w\-]+)")
NOTEBOOKS = ["01_basketrec_experiments", "02_api_benchmark"]
CAPTION_MAX = 70


def _plain(inlines, registry) -> str:
    out = []
    for tok in inlines or []:
        if isinstance(tok, (Text, Bold, Italic, Code)):
            out.append(tok.text)
        elif isinstance(tok, Math):
            out.append(tok.latex)
        elif isinstance(tok, XRef):
            out.append(registry.label_text(tok.label))
    text = " ".join("".join(out).split())
    return text if len(text) <= CAPTION_MAX else text[:CAPTION_MAX - 1].rstrip() + "…"


def _notebook_cells() -> list[tuple[str, int | None, str, str]]:
    """(notebook, so thu tu o chay, tieu de muc gan nhat, ma nguon) cho moi o ma cua cac notebook thuc nghiem."""
    cells = []
    for name in NOTEBOOKS:
        nb = json.loads((ROOT / "experiments" / f"{name}.ipynb").read_text(encoding="utf-8"))
        heading = ""
        for cell in nb["cells"]:
            source = "".join(cell["source"])
            if cell["cell_type"] == "markdown":
                titles = [line.lstrip("#").strip() for line in source.splitlines() if line.startswith("##")]
                heading = titles[-1] if titles else heading
            elif cell["cell_type"] == "code":
                cells.append((name, cell.get("execution_count"), heading, source))
    return cells


def _producer(path: str, cells) -> str:
    stem = Path(path).stem
    if path.startswith(("experiments/figures/", "experiments/results/tables/")):
        for name, count, heading, source in cells:
            if f'"{stem}"' in source:
                return f"{name}.ipynb, mục {heading}, ô In [{count}]"
        raise KeyError(f"Không tìm thấy ô notebook sinh ra {path}")
    if path.startswith("report/assets/diagrams/"):
        if (ROOT / "report" / "diagrams" / f"{stem}.puml").exists():
            return f"report/diagrams/{stem}.puml (dựng bằng report/tools/render_diagrams.py)"
        return f"report/tools/flow_figures.py, hàm {stem}"
    if path.startswith("report/assets/concepts/"):
        return f"report/tools/concept_figures.py, hàm {stem}"
    if path.startswith("report/assets/screens/"):
        return "Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright)"
    if path.startswith("report/src/"):
        return f"Soạn trong {path}"
    raise KeyError(f"Chưa biết nguồn của {path}")


def build_map(src_dir: Path = ROOT / "report" / "src", results_json: Path = DEFAULT_RESULTS) -> list[dict]:
    files = yaml.safe_load((src_dir / "order.yaml").read_text(encoding="utf-8"))["files"]
    values = {"meta": yaml.safe_load((src_dir / "metadata.yaml").read_text(encoding="utf-8"))}
    values.update(json.loads(results_json.read_text(encoding="utf-8")))

    included = {}  # nhan bang -> tep duoc nhung
    texts = {name: (src_dir / name).read_text(encoding="utf-8") for name in files}
    for text in texts.values():
        for path in INCLUDE_RE.findall(text):
            for label in TABLE_LABEL_RE.findall((ROOT / path).read_text(encoding="utf-8")):
                included[label] = path

    parts = [parse_markdown(texts[name], ROOT, values, False) for name in files]
    registry = assign_numbers(parts)
    cells = _notebook_cells()
    rows = []
    for name, blocks in zip(files, parts):
        for block in blocks:
            if isinstance(block, Figure):
                path = Path(block.path).as_posix()
                rows.append({"kind": "Hình", "number": registry.number_of(block), "caption": _plain(block.caption, registry),
                             "file": path, "producer": _producer(path, cells)})
            elif isinstance(block, Table) and block.caption is not None:
                path = included.get(block.label, f"report/src/{name}")
                rows.append({"kind": "Bảng", "number": registry.number_of(block), "caption": _plain(block.caption, registry),
                             "file": path, "producer": _producer(path, cells)})
    return rows


def to_markdown(rows: list[dict]) -> str:
    lines = ["| Bảng/Hình | Nội dung | Tệp trong repo | Sinh ra từ |", "|---|---|---|---|"]
    for r in rows:
        cells = [f"{r['kind']} {r['number']}", r["caption"], f"`{r['file']}`", r["producer"]]
        lines.append("| " + " | ".join(c.replace("|", r"\|") for c in cells) + " |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Bảng đối chiếu bảng, hình của báo cáo với nguồn sinh ra")
    parser.add_argument("--out", type=Path, default=ROOT / "report" / "build" / "source_map.md")
    args = parser.parse_args(argv)
    rows = build_map()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(to_markdown(rows), encoding="utf-8", newline="\n")
    print(json.dumps({"out": str(args.out), "rows": len(rows)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
