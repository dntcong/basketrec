# Ghep nhieu anh trang thanh mot anh luoi de soat nhanh.
# Cach dung: python -m report.tools.contact_sheet --pages-dir report/build/pages --first 1 --last 9 --cols 3 --out sheet.png
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pymupdf


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Ghép ảnh trang thành lưới")
    parser.add_argument("--pages-dir", type=Path, required=True)
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int, default=9)
    parser.add_argument("--cols", type=int, default=3)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    files = [args.pages_dir / f"page-{n:03d}.png" for n in range(args.first, args.last + 1)]
    files = [f for f in files if f.exists()]
    pixmaps = [pymupdf.Pixmap(str(f)) for f in files]
    w, h = pixmaps[0].width, pixmaps[0].height
    rows = (len(pixmaps) + args.cols - 1) // args.cols
    sheet = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, w * args.cols, h * rows), False)
    sheet.set_rect(sheet.irect, (200, 200, 200))
    for i, pix in enumerate(pixmaps):
        if pix.alpha:
            pix = pymupdf.Pixmap(pix, 0)
        pix.set_origin((i % args.cols) * w, (i // args.cols) * h)
        sheet.copy(pix, pix.irect)
    sheet.save(str(args.out))
    print(f"{len(pixmaps)} trang -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
