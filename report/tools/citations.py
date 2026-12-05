# Quan ly trich dan (danh so theo lan trich dau tien) va dinh dang tai lieu theo chuan IEEE.
# Chu in nghieng tra ve duoi dang *...* de bo ghi docx xu ly nhu van ban thuong.
from __future__ import annotations


class CitationRegistry:
    def __init__(self, refs: dict):
        self._refs = refs
        self._order: list[str] = []
        self._num: dict[str, int] = {}

    def cite(self, keys) -> str:
        nums = []
        for key in keys:
            if key not in self._refs:
                raise KeyError(f"Tài liệu chưa khai báo: {key}")
            if key not in self._num:
                self._order.append(key)
                self._num[key] = len(self._order)
            nums.append(self._num[key])
        return compress_numbers(nums)

    def ordered(self) -> list[dict]:
        return [self._refs[k] for k in self._order]

    def check_all_cited(self) -> None:
        missing = [k for k in self._refs if k not in self._num]
        if missing:
            raise ValueError("Tài liệu không được trích trong bài: " + ", ".join(missing))


def compress_numbers(nums) -> str:
    """[1,2,3,5] -> "[1]–[3], [5]" (gop tu 3 so lien tiep tro len)."""
    nums = sorted(set(nums))
    parts = []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append(f"[{nums[i]}]–[{nums[j]}]")
        else:
            parts.extend(f"[{x}]" for x in nums[i: j + 1])
        i = j + 1
    return ", ".join(parts)


def _authors(names: list[str], editors: bool = False) -> str:
    if len(names) > 6:
        text = f"{names[0]} et al."
    elif len(names) == 1:
        text = names[0]
    elif len(names) == 2:
        text = f"{names[0]} and {names[1]}"
    else:
        text = ", ".join(names[:-1]) + ", and " + names[-1]
    if editors:
        text += ", Eds." if len(names) > 1 else ", Ed."
    return text


def _quoted(title: str) -> str:
    # Ngoac kep cong theo IEEE; dau phay nam trong ngoac, tru khi tieu de da ket thuc bang ? hoac !
    return f"“{title}”" if title.endswith(("?", "!")) else f"“{title},”"


def _online(ref: dict) -> str:
    parts = []
    if ref.get("accessed"):
        parts.append(f"Accessed: {ref['accessed']}.")
    if ref.get("url"):
        parts.append(f"[Online]. Available: {ref['url']}")
    return " ".join(parts)


def _join(items) -> str:
    return ", ".join(str(x) for x in items if x not in (None, ""))


def format_ieee(ref: dict, n: int) -> str:
    kind = ref.get("type", "journal")
    who = _authors(ref.get("authors", []), ref.get("editors", False))
    year = ref.get("year")
    doi = f"doi: {ref['doi']}" if ref.get("doi") else None
    pages = f"pp. {ref['pages']}" if ref.get("pages") else None

    if kind == "conference":
        body = f"{who}, {_quoted(ref['title'])} in *{ref['venue']}*, " + _join(
            [ref.get("address"), year, pages, doi]) + "."
    elif kind == "journal":
        body = f"{who}, {_quoted(ref['title'])} *{ref['venue']}*, " + _join([
            f"vol. {ref['volume']}" if ref.get("volume") else None,
            f"no. {ref['issue']}" if ref.get("issue") else None,
            f"Art. no. {ref['article']}" if ref.get("article") else None,
            pages, year, doi]) + "."
    elif kind == "book":
        edition = f", {ref['edition']} ed." if ref.get("edition") else "."
        place = f"{ref['address']}: {ref['publisher']}" if ref.get("address") else ref.get("publisher")
        body = f"{who}, *{ref['title']}*{edition} " + _join([place, year, doi]) + "."
    elif kind == "report":
        body = f"{who}, {_quoted(ref['title'])} " + _join([
            ref.get("publisher"), ref.get("address"),
            f"Rep. {ref['number']}" if ref.get("number") else None, year]) + "."
    elif kind in ("web", "dataset"):
        body = f"{who}, {_quoted(ref['title'])} " + _join([ref.get("venue"), year]) + "."
    else:
        raise ValueError(f"Loại tài liệu không hỗ trợ: {kind}")

    online = _online(ref) if (kind in ("web", "dataset", "report") or not ref.get("doi")) else ""
    text = f"[{n}] {body}"
    return f"{text} {online}" if online else text
