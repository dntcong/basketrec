# Ve cac trang PDF thanh anh PNG de soat bang mat.
# Cach dung: python -m report.tools.render_pages --pdf report/build/report.pdf --pages 1-12 --out report/build/pages
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pymupdf


def parse_pages(spec: str, total: int) -> list[int]:
    """'1-3,7' -> [1, 2, 3, 7]; 'all' -> moi trang (danh so tu 1)."""
    if spec == "all":
        return list(range(1, total + 1))
    pages: list[int] = []
    for part in spec.split(","):
        start, _, end = part.partition("-")
        first, last = int(start), int(end or start)
        pages.extend(p for p in range(first, last + 1) if 1 <= p <= total)
    return pages


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mac dinh cp1252
    parser = argparse.ArgumentParser(description="Vẽ trang PDF thành PNG")
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--pages", default="1-12")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dpi", type=int, default=80)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(str(args.pdf)) as pdf:
        for number in parse_pages(args.pages, pdf.page_count):
            pdf[number - 1].get_pixmap(dpi=args.dpi).save(str(args.out / f"page-{number:03d}.png"))
        print(f"{pdf.page_count} trang; đã vẽ {args.pages}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
