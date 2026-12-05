"""Lay anh minh hoa nguon mo cho san pham pho bien va quay hang cua BasketRec.

Nguon: Openverse, Wikimedia Commons, Open Food Facts (deu khong can khoa API). Chi nhan giay phep CC0, phan cong
cong, CC BY, CC BY-SA. Anh duoc cat giua thanh hinh vuong, thu nho va luu WebP; nguon, tac gia, giay phep ghi vao
credits.json de hien thi tren giao dien.

Cach dung (tu thu muc goc repo):
  .venv/Scripts/python.exe web/tools/fetch_images.py              # lay anh con thieu
  .venv/Scripts/python.exe web/tools/fetch_images.py --force      # lay lai tat ca
  .venv/Scripts/python.exe web/tools/fetch_images.py --sheet out.png --sample 48   # bang ghep de soat bang mat
  .venv/Scripts/python.exe web/tools/fetch_images.py --fix-credits  # bo sung lien ket giay phep con thieu
  .venv/Scripts/python.exe web/tools/fetch_images.py --check        # kiem tra anh va ghi nguon
"""
import argparse
import html
import io
import json
import random
import re
import sqlite3
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
import yaml
from PIL import Image, ImageDraw, ImageFont

TOOL_DIR = Path(__file__).resolve().parent


def load_config() -> dict:
    cfg = yaml.safe_load((TOOL_DIR / "images_config.yaml").read_text(encoding="utf-8"))
    for key in ("db_path", "output_dir"):
        cfg[key] = (TOOL_DIR / cfg[key]).resolve()
    return cfg


class Http:
    """Phien HTTP dung chung, nghi giua cac yeu cau de khong lam phien dich vu."""

    def __init__(self, cfg: dict):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = cfg["user_agent"]
        self.timeout = cfg["timeout_seconds"]
        self.default_delay, self.host_delays = cfg["request_delay_seconds"], cfg["host_delays"]
        self.retry_cap, self.max_retries = cfg["retry_after_cap_seconds"], cfg["max_retries"]
        self.last = {}                       # lan goi gan nhat theo tung may chu

    def get(self, url: str, timeout: float | None = None, **params):
        host = urlparse(url).netloc
        delay = self.host_delays.get(host, self.default_delay)
        for attempt in range(self.max_retries + 1):
            wait = delay - (time.monotonic() - self.last.get(host, 0.0))
            if wait > 0:
                time.sleep(wait)
            try:
                response = self.session.get(url, params=params or None, timeout=timeout or self.timeout)
            finally:
                self.last[host] = time.monotonic()
            if response.status_code == 429 and attempt < self.max_retries:
                retry_after = response.headers.get("Retry-After", "")
                pause = min(int(retry_after) if retry_after.isdigit() else self.retry_cap, self.retry_cap)
                print(f"  {host} giới hạn tốc độ, chờ {pause} s", file=sys.stderr)
                time.sleep(pause)
                continue
            response.raise_for_status()
            return response
        return response


def simplify(name: str, drop_words: set) -> str:
    words = [w for w in re.split(r"[^A-Za-z]+", name) if w and w.lower() not in drop_words]
    return " ".join(words) or name


def normalize_license(text: str) -> str | None:
    """Doi ten giay phep ve mot trong cc0, pdm, by, by-sa; giay phep khac tra None."""
    t = text.lower().replace("_", "-").strip()
    if t in ("cc0", "pdm") or "public domain" in t or t.startswith("cc0") or t == "pd":
        return "cc0" if "cc0" in t else "pdm"
    if re.match(r"^(cc[- ])?by[- ]sa\b", t):
        return "by-sa"
    if re.match(r"^(cc[- ])?by\b", t) and "nc" not in t and "nd" not in t:
        return "by"
    return None


def license_version_of(name: str) -> str:
    match = re.search(r"\b(\d\.\d)\b", name)
    return match.group(1) if match else ""


def canonical_license_url(license_name: str, version: str) -> str:
    """Lien ket toi van ban giay phep khi nguon anh khong ghi; rong neu chua biet phien ban CC BY, BY-SA."""
    if license_name == "cc0":
        return "https://creativecommons.org/publicdomain/zero/1.0/"
    if license_name == "pdm":
        return "https://creativecommons.org/publicdomain/mark/1.0/"
    return f"https://creativecommons.org/licenses/{license_name}/{version}/" if version else ""


def search_openverse(http: Http, cfg: dict, query: str) -> list[dict]:
    data = http.get(cfg["endpoints"]["openverse"], timeout=cfg["openverse_timeout_seconds"], q=query, license=",".join(cfg["licenses"]),
                    page_size=cfg["candidates_per_query"], mature="false").json()
    return [{"url": r["url"], "source": f"Openverse ({r.get('source', '')})", "title": r.get("title") or "",
             "creator": r.get("creator") or "", "license": r["license"], "license_version": r.get("license_version") or "",
             "license_url": r.get("license_url") or "", "landing_url": r.get("foreign_landing_url") or r["url"], "width": r.get("width"), "height": r.get("height")}
            for r in data.get("results", [])]


def search_commons(http: Http, cfg: dict, query: str) -> list[dict]:
    data = http.get(cfg["endpoints"]["commons"], action="query", format="json", generator="search",
                    gsrsearch=f"{query} filetype:bitmap", gsrnamespace=6, gsrlimit=cfg["candidates_per_query"],
                    prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=cfg["commons_thumb_width"]).json()
    found = []
    for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        license_name = meta.get("LicenseShortName", {}).get("value", "")
        artist = re.sub(r"<[^>]+>", "", html.unescape(meta.get("Artist", {}).get("value", ""))).strip()
        found.append({"url": info.get("thumburl") or info.get("url"), "source": "Wikimedia Commons",
                      "title": page.get("title", "").removeprefix("File:"), "creator": artist, "license": license_name,
                      "license_version": license_version_of(license_name),
                      "license_url": meta.get("LicenseUrl", {}).get("value", ""),
                      "landing_url": info.get("descriptionurl", ""),
                      "width": info.get("width"), "height": info.get("height")})
    return found


def search_openfoodfacts(http: Http, cfg: dict, query: str) -> list[dict]:
    credit = cfg["openfoodfacts_credit"]
    data = http.get(cfg["endpoints"]["openfoodfacts"], search_terms=query, search_simple=1, action="process", json=1,
                    page_size=cfg["candidates_per_query"], fields="code,product_name,image_front_url").json()
    return [{"url": p["image_front_url"], "source": "Open Food Facts", "title": p.get("product_name") or "",
             "creator": credit["creator"], "license": credit["license"], "license_version": credit["license_version"],
             "license_url": canonical_license_url(credit["license"], credit["license_version"]),
             "landing_url": cfg["endpoints"]["openfoodfacts_product"] + str(p.get("code", "")),
             "width": None, "height": None}
            for p in data.get("products", []) if p.get("image_front_url")]


SEARCHERS = {"openverse": search_openverse, "commons": search_commons, "openfoodfacts": search_openfoodfacts}


def to_square_webp(content: bytes, size: int, quality: int) -> bytes:
    image = Image.open(io.BytesIO(content))
    image = image.convert("RGB")
    side = min(image.size)
    left, top = (image.width - side) // 2, (image.height - side) // 2
    image = image.crop((left, top, left + side, top + side)).resize((size, size), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    image.save(out, "WEBP", quality=quality, method=6)
    return out.getvalue()


def fetch_one(http: Http, cfg: dict, queries: list[str], searchers: list, used: set) -> tuple[bytes, dict] | None:
    """Thu lan luot tung tu khoa va tung nguon; tra ve anh dau tien hop le chua dung cho muc khac."""
    excluded = set(cfg["exclude_urls"])
    for query in queries:
        for search in searchers:
            try:
                candidates = search(http, cfg, query)
            except (requests.RequestException, ValueError) as err:
                print(f"  bo qua {search.__name__} '{query}': {err}", file=sys.stderr)
                continue
            for c in candidates:
                license_code = normalize_license(c["license"])
                too_small = c["width"] and c["height"] and min(c["width"], c["height"]) < cfg["min_source_size"]
                if not c["url"] or license_code is None or c["url"] in excluded or c["url"] in used or too_small:
                    continue
                try:
                    content = to_square_webp(http.get(c["url"]).content, cfg["image_size"], cfg["webp_quality"])
                except (requests.RequestException, OSError) as err:
                    print(f"  không tải được {c['url']}: {err}", file=sys.stderr)
                    if getattr(getattr(err, "response", None), "status_code", None) == 429:
                        break                # nguon dang gioi han toc do: chuyen sang nguon khac
                    continue
                used.add(c["url"])
                return content, {**c, "license": license_code, "query": query}
    return None


def read_targets(cfg: dict) -> tuple[list, list]:
    with sqlite3.connect(f"file:{cfg['db_path']}?mode=ro", uri=True) as con:
        default = con.execute("SELECT config_id FROM mining_configs WHERE is_default = 1").fetchone()[0]
        products = con.execute(
            """SELECT p.product_id, p.product_name, a.aisle FROM popular_items pi
               JOIN products p ON p.product_id = pi.product_id JOIN aisles a ON a.aisle_id = p.aisle_id
               WHERE pi.config_id = ? ORDER BY pi.rank LIMIT ?""", (default, cfg["n_products"])).fetchall()
        aisles = con.execute("SELECT aisle_id, aisle FROM aisles ORDER BY aisle_id").fetchall()
    return products, aisles


def run(cfg: dict, force: bool, only: str | None) -> None:
    http = Http(cfg)
    out = cfg["output_dir"]
    credits_path = out / "credits.json"
    credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path.exists() else {"products": {}, "aisles": {}}
    used = {entry["url"] for group in credits.values() for entry in group.values()}
    products, aisles = read_targets(cfg)
    drop = {w.lower() for w in cfg["drop_words"]}
    jobs = []
    if only in (None, "products"):
        overrides = {int(k): v for k, v in cfg["query_overrides"]["products"].items()}
        skipped = set(cfg["no_image_products"])
        for pid, name, aisle in products:
            if pid in skipped:
                continue
            queries = [overrides[pid]] if pid in overrides else [simplify(name, drop), name]
            jobs.append(("products", pid, name, queries, [SEARCHERS[s] for s in cfg["sources"]["products"]]))
    if only in (None, "aisles"):
        overrides = {int(k): v for k, v in cfg["query_overrides"]["aisles"].items()}
        for aid, aisle in aisles:
            queries = [overrides[aid]] if aid in overrides else [aisle, f"{aisle} grocery"]
            jobs.append(("aisles", aid, aisle, queries, [SEARCHERS[s] for s in cfg["sources"]["aisles"]]))
    for group, key, name, queries, searchers in jobs:
        target = out / group / f"{key}.webp"
        if target.exists() and not force and str(key) in credits[group]:
            continue
        result = fetch_one(http, cfg, list(dict.fromkeys(queries)), searchers, used)
        if result is None:
            print(f"không tìm được ảnh: {group} {key} {name}")
            continue
        content, credit = result
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        credits[group][str(key)] = {"name": name, **{k: credit[k] for k in
                                    ("query", "source", "title", "creator", "license", "license_version",
                                     "license_url", "landing_url", "url")}}
        save_credits(credits_path, credits)
        print(f"{group} {key} {name}: {credit['source']} {credit['license']}")
    completed = complete_licenses(http, cfg, credits)
    save_credits(credits_path, credits)
    print(f"Ảnh sản phẩm: {len(credits['products'])}/{len(products)}; ảnh quầy hàng: {len(credits['aisles'])}/{len(aisles)}; "
          f"bổ sung giấy phép cho {completed} ảnh Commons")


def save_credits(path: Path, credits: dict) -> None:
    path.write_text(json.dumps(credits, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


def complete_licenses(http: Http, cfg: dict, credits: dict) -> int:
    """Bo sung lien ket giay phep: CC0, PDM va muc da biet phien ban dung lien ket chuan; anh Commons con thieu
    phien ban thi hoi theo lo ten tep. Bi gioi han toc do thi dung, giu phan da xong, chay lai --fix-credits sau."""
    entries = [entry for group in credits.values() for entry in group.values()]
    for entry in entries:
        if not entry.get("license_url"):
            entry["license_url"] = canonical_license_url(entry["license"], entry.get("license_version", ""))
    pending = [entry for entry in entries if entry["source"] == "Wikimedia Commons" and not entry["license_url"]]
    size, done = cfg["commons_batch_titles"], 0
    for start in range(0, len(pending), size):
        chunk = pending[start:start + size]
        try:
            data = http.get(cfg["endpoints"]["commons"], action="query", format="json", prop="imageinfo",
                            iiprop="extmetadata", titles="|".join(f"File:{e['title']}" for e in chunk)).json()
        except requests.RequestException as error:
            print(f"  dừng bổ sung giấy phép, còn {len(pending) - done} ảnh ({error.__class__.__name__})", file=sys.stderr)
            break
        meta_by_title = {page.get("title", "").removeprefix("File:"): (page.get("imageinfo") or [{}])[0].get("extmetadata", {})
                         for page in data.get("query", {}).get("pages", {}).values()}
        for entry in chunk:
            meta = meta_by_title.get(entry["title"], {})
            entry["license_version"] = license_version_of(meta.get("LicenseShortName", {}).get("value", ""))
            entry["license_url"] = (meta.get("LicenseUrl", {}).get("value", "")
                                    or canonical_license_url(entry["license"], entry["license_version"]))
            done += 1
    return done


def check(cfg: dict) -> int:
    """Moi anh co muc ghi nguon kem lien ket giay phep va nguoc lai; du anh quay hang; du ty le san pham co anh rieng."""
    out = cfg["output_dir"]
    credits = json.loads((out / "credits.json").read_text(encoding="utf-8"))
    products, aisles = read_targets(cfg)
    problems = []
    for group in ("products", "aisles"):
        files = {path.stem for path in (out / group).glob("*.webp")}
        problems += [f"{group}/{key}.webp chưa có ghi nguồn" for key in sorted(files - set(credits[group]))]
        problems += [f"{group} {key} có ghi nguồn nhưng thiếu ảnh" for key in sorted(set(credits[group]) - files)]
        problems += [f"{group} {key} thiếu liên kết giấy phép" for key, e in credits[group].items() if not e.get("license_url")]
    if len(credits["aisles"]) < len(aisles):
        problems.append(f"ảnh quầy hàng {len(credits['aisles'])}/{len(aisles)}")
    share = len(credits["products"]) / len(products)
    if share < cfg["min_product_share"]:
        problems.append(f"tỷ lệ sản phẩm có ảnh riêng {share:.0%}, cần từ {cfg['min_product_share']:.0%}")
    for problem in problems:
        print("  " + problem)
    print(f"Ảnh sản phẩm {len(credits['products'])}/{len(products)} ({share:.0%}), ảnh quầy hàng "
          f"{len(credits['aisles'])}/{len(aisles)}: {'chưa đạt' if problems else 'đạt'}")
    return 1 if problems else 0


def contact_sheet(cfg: dict, path: Path, sample: int, seed: int) -> None:
    """Bang ghep anh ngau nhien kem ten de soat bang mat."""
    credits = json.loads((cfg["output_dir"] / "credits.json").read_text(encoding="utf-8"))
    entries = [(g, k, v["name"]) for g in ("products", "aisles") for k, v in credits[g].items()]
    chosen = random.Random(seed).sample(entries, min(sample, len(entries)))
    cell, cols = 200, 8
    rows = (len(chosen) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 34)), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    for i, (group, key, name) in enumerate(chosen):
        x, y = (i % cols) * cell, (i // cols) * (cell + 34)
        sheet.paste(Image.open(cfg["output_dir"] / group / f"{key}.webp").resize((cell - 8, cell - 8)), (x + 4, y + 4))
        draw.text((x + 4, y + cell - 2), f"{group[0]}{key} {name}"[:30], fill="black", font=font)
    sheet.save(path)
    print("Đã ghi", path)


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="lấy lại cả ảnh đã có")
    parser.add_argument("--only", choices=["products", "aisles"])
    parser.add_argument("--sheet", type=Path, help="chỉ tạo bảng ghép ảnh để soát")
    parser.add_argument("--fix-credits", action="store_true", help="chỉ bổ sung phiên bản và liên kết giấy phép")
    parser.add_argument("--check", action="store_true", help="chỉ kiểm tra ảnh và ghi nguồn, không tải gì")
    parser.add_argument("--sample", type=int, default=48)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args(argv)
    cfg = load_config()
    if args.check:
        return check(cfg)
    if args.sheet:
        contact_sheet(cfg, args.sheet, args.sample, args.seed)
    elif args.fix_credits:
        credits_path = cfg["output_dir"] / "credits.json"
        credits = json.loads(credits_path.read_text(encoding="utf-8"))
        print("Bổ sung giấy phép cho", complete_licenses(Http(cfg), cfg, credits), "ảnh")
        save_credits(credits_path, credits)
    else:
        run(cfg, args.force, args.only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
