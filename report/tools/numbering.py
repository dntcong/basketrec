# Danh so muc, hinh, bang, cong thuc, thuat toan theo chuong
# va tao chu cho tham chieu cheo (@fig:..., @tbl:..., @eq:..., @sec:..., @algo:...).
from __future__ import annotations

import re
from dataclasses import dataclass

from report.tools.mdparse import Algorithm, CodeBlock, Equation, Figure, Heading, Table

APPENDIX_RE = re.compile(r"^phụ lục\s+([A-Z])\b", re.IGNORECASE)
KIND_PREFIX = {"fig": "Hình", "tbl": "Bảng", "algo": "Thuật toán", "code": "Đoạn mã"}


@dataclass
class Entry:
    kind: str          # sec, named, fig, tbl, eq, algo, code
    number: str        # "2.3", "A.1", hoac chu tieu de voi muc khong danh so
    level: int = 0


class Registry:
    """Luu so thu tu theo nhan va theo tung khoi."""

    def __init__(self):
        self._by_label: dict[str, Entry] = {}
        self._by_block: dict[int, Entry] = {}

    def add(self, block, entry: Entry) -> None:
        self._by_block[id(block)] = entry
        label = getattr(block, "label", None)
        if label:
            if label in self._by_label:
                raise ValueError(f"Nhãn bị trùng: {label}")
            self._by_label[label] = entry

    def _entry(self, label: str) -> Entry:
        if label not in self._by_label:
            raise KeyError(f"Tham chiếu không tồn tại: {label}")
        return self._by_label[label]

    def number(self, label: str) -> str:
        return self._entry(label).number

    def number_of(self, block) -> str | None:
        entry = self._by_block.get(id(block))
        return entry.number if entry else None

    def label_text(self, label: str) -> str:
        entry = self._entry(label)
        if entry.kind == "sec":
            return f"Chương {entry.number}" if entry.level == 1 else f"mục {entry.number}"
        if entry.kind == "named":
            return entry.number
        if entry.kind == "eq":
            return f"({entry.number})"
        return f"{KIND_PREFIX[entry.kind]} {entry.number}"


def _kind(block) -> str | None:
    if isinstance(block, Figure):
        return "fig"
    if isinstance(block, Table) and block.caption is not None:
        return "tbl"
    if isinstance(block, Equation):
        return "eq"
    if isinstance(block, Algorithm):
        return "algo"
    if isinstance(block, CodeBlock) and block.caption is not None:
        return "code"
    return None


def assign_numbers(parts: list[list]) -> Registry:
    """Duyet cac khoi theo thu tu, danh so theo chuong (hoac theo chu cai phu luc)."""
    reg = Registry()
    chapter = 0
    prefix: str | None = None
    sec = [0, 0]
    counters: dict[str, int] = {}

    for blocks in parts:
        for block in blocks:
            if isinstance(block, Heading):
                if block.numbered:
                    if block.level == 1:
                        chapter += 1
                        prefix = str(chapter)
                        sec = [0, 0]
                        counters = {}
                        number = prefix
                    elif prefix is None or not prefix.isdigit():
                        raise ValueError(f"Tiêu đề có số nằm ngoài chương: {block.text}")
                    elif block.level == 2:
                        sec = [sec[0] + 1, 0]
                        number = f"{prefix}.{sec[0]}"
                    else:
                        sec[1] += 1
                        number = f"{prefix}.{sec[0]}.{sec[1]}"
                    reg.add(block, Entry("sec", number, block.level))
                else:
                    m = APPENDIX_RE.match(block.text.strip())
                    if m:
                        prefix = m.group(1).upper()
                        counters = {}
                    elif block.level == 1:
                        prefix = None
                        counters = {}
                    if block.label:
                        reg.add(block, Entry("named", block.text, block.level))
                continue

            kind = _kind(block)
            if kind is None:
                continue
            if prefix is None:
                raise ValueError(f"Phần tử có số thứ tự nằm ngoài chương: {type(block).__name__} "
                                 f"{getattr(block, 'label', None)}")
            counters[kind] = counters.get(kind, 0) + 1
            reg.add(block, Entry(kind, f"{prefix}.{counters[kind]}"))
    return reg
