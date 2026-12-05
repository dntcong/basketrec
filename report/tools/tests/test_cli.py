# Kiem thu cac lenh dong lenh in duoc tieng Viet tren console Windows (cp1252)
import json
import os
import subprocess
import sys
from pathlib import Path

import docx
import pymupdf

ROOT = Path(__file__).resolve().parents[3]


def run_cli(module: str, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="cp1252")
    return subprocess.run([sys.executable, "-m", module, *args], cwd=ROOT, env=env, capture_output=True)


def test_render_pages_cli_survives_cp1252_console(tmp_path):
    pdf_path = tmp_path / "a.pdf"
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.save(str(pdf_path))
    result = run_cli("report.tools.render_pages", "--pdf", str(pdf_path), "--pages", "all",
                     "--out", str(tmp_path / "pages"))
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert "trang" in result.stdout.decode("utf-8")


def test_check_report_cli_survives_cp1252_console(tmp_path):
    d = docx.Document()
    d.add_paragraph("Cô góp ý: sửa lại.")
    path = tmp_path / "x.docx"
    d.save(str(path))
    manifest = tmp_path / "m.json"
    manifest.write_text(json.dumps({"numbers": [], "stats": {"references": 0}}), encoding="utf-8")
    result = run_cli("report.tools.check_report", "--docx", str(path), "--manifest", str(manifest))
    assert result.returncode == 1, result.stderr.decode("utf-8", "replace")
    assert "Cô góp ý" in result.stdout.decode("utf-8")
