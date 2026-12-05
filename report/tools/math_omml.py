# Chuyen cong thuc LaTeX sang Equation cua Word (OMML)
# va trich cac cong thuc co da viet san trong file gop y goc.
from __future__ import annotations

import copy
import os
import re
from functools import lru_cache
from pathlib import Path

import docx
from latex2mathml.converter import convert
from lxml import etree

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
DEFAULT_XSL = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
NUMBER_RE = re.compile(r"\((\d+\.\d+)\)")


@lru_cache(maxsize=1)
def _xslt() -> etree.XSLT:
    path = os.environ.get("MML2OMML_XSL", DEFAULT_XSL)
    if not Path(path).exists():
        raise FileNotFoundError(f"Không tìm thấy MML2OMML.XSL: {path} (đặt biến môi trường MML2OMML_XSL)")
    return etree.XSLT(etree.parse(path))


def latex_to_omml(latex: str) -> etree._Element:
    """LaTeX -> MathML (latex2mathml) -> OMML (XSLT cua Office). Tra ve phan tu m:oMath."""
    mathml = convert(latex)
    result = _xslt()(etree.fromstring(mathml.encode("utf-8")))
    root = result.getroot()
    if root is None or root.tag != f"{{{M_NS}}}oMath":
        raise ValueError(f"Không chuyển được công thức: {latex}")
    return root


def load_teacher_equations(docx_path: Path) -> dict[str, etree._Element]:
    """Doc file gop y goc, tra ve {"2.5": m:oMath} theo nhan "(c.n)" trong cung doan."""
    document = docx.Document(str(docx_path))
    found: dict[str, etree._Element] = {}
    for paragraph in document.element.body.iter(f"{{{W_NS}}}p"):
        maths = [m for m in paragraph if m.tag == f"{{{M_NS}}}oMath"]
        if not maths:
            continue
        label_text = "".join(
            t.text or "" for t in paragraph.iter(f"{{{W_NS}}}t")
            if not any(a.tag == f"{{{M_NS}}}oMath" for a in t.iterancestors())
        )
        m = NUMBER_RE.search(label_text)
        if not m:
            continue
        key = m.group(1)
        if key in found:
            raise ValueError(f"Công thức của cô bị trùng số: {key}")
        found[key] = copy.deepcopy(maths[0])
    return found
