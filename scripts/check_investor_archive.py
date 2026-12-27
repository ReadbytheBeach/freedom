"""Validate public metadata offline, optionally against a local original-file repository."""
from collections import Counter
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "investor-archive"


def rows(name):
    with (ARCHIVE / name).open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.DictReader(fp))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check(originals=None):
    sources = rows("catalog.csv")
    records = {x["id"]: x for x in sources}
    require(len(sources) == len(records), "Duplicate ID")
    hashes = set()
    for key, r in records.items():
        require(re.fullmatch(r"[A-Z]{2}-[A-Za-z0-9-]+", key), key)
        link = urlsplit(r["url"])
        require(link.scheme == "https" and link.hostname and not (link.username or link.query), key)
        date.fromisoformat(r["retrieved_sgt"])
        if r["status"] == "仅线索":
            require(not any(r[k] for k in ("sha256","format","bytes","pdf_pages")), key)
            continue
        sha = r["sha256"]
        require(r["status"] == "已保存" and int(r["bytes"]) > 0, key)
        require(re.fullmatch(r"[a-f0-9]{64}", sha) and sha not in hashes, key)
        hashes.add(sha)
        if r["format"] == "md":
            require(re.fullmatch(r"DY-n[0-9]{3}", key) and not r["pdf_pages"], key)
        else:
            require(r["format"] in ("pdf","html","jpg"), key)
        if r["format"] == "pdf":
            require(int(r["pdf_pages"]) >= 1, key)
        if originals:
            p = originals / "documents" / key[:2] / (key+"."+r["format"])
            require(p.resolve().is_relative_to((originals / "documents").resolve()) and not p.is_symlink(), key)
            require(p.is_file() and p.stat().st_size == int(r["bytes"]), key)
            require(hashlib.sha256(p.read_bytes()).hexdigest() == sha, key)
    if originals:
        require(len([p for p in (originals / "documents").rglob("*") if p.is_file()]) == len(hashes),
                "Unregistered original file")
    for prefix, start, end in (("WB-",1977,2024), ("BR-early",1965,1976), ("BR-",1994,2025),
                               ("CM-blue",1977,1982), ("CM-",1983,2009)):
        for year in range(start, end+1):
            require(records[prefix+str(year)]["sha256"], (prefix, year))
    blogs = {k for k, r in records.items() if r["format"] == "md"}
    require(blogs == {f"DY-n{i:03}" for i in range(1, 598)}, "Blog series missing or unexpected IDs")
    reviewed = rows("reviewed.csv")
    checked = {}
    for row in reviewed:
        key = row["source_id"]
        require(key not in checked and row["sha256"] and records[key]["sha256"] == row["sha256"], key)
        require(row["status"] in {"已读本版全文", "已读博文正文", "已核影像", "局部核对"}, key)
        require(all(row[field].strip() for field in ("locator", "lesson", "uncertainty")), key)
        if row["status"] in {"已读博文正文", "已核影像"}:
            require(records[key]["format"] == ("md" if row["status"] == "已读博文正文" else "jpg"), key)
        checked[key] = row["status"]
    for key, record in records.items():
        default = "未登记通读" if record["sha256"] else "待取件"
        require(record["reading_status"] == checked.get(key, default), key)
    print(f"{len(reviewed)} verified records.", dict(Counter(checked.values())))
    reading = rows("reading.csv")
    for r in reading:
        src = records[r["source_id"]]
        require(r["source_url"] == src["url"] and r["evidence_access"] == src["status"], r["work"])
        require(r["locator"] and r["person"] and r["relation"], r["work"])
        if r["related_copy"]:
            require(records[r["related_copy"]]["sha256"], r["work"])
    sections = rows("sections.csv")
    unique_sections = set()
    for row in sections:
        key = row["source_id"]
        src = records[key]
        page = int(row["pdf_page"])
        identity = (key, page, row["title"])
        require(src["format"] == "pdf" and 1 <= page <= int(src["pdf_pages"]), identity)
        require(row["credit"] and identity not in unique_sections, identity)
        unique_sections.add(identity)
        if row["parallel_copy"]:
            require(records[row["parallel_copy"]]["sha256"], identity)
    gaps = rows("gaps.csv")
    missing = {key for key, r in records.items() if r["status"] == "仅线索"}
    require(len(gaps) == len(missing) and {r["source_id"] for r in gaps} == missing, "Gap coverage")
    for row in gaps:
        key = row["source_id"]
        require(row["url"] == records[key]["url"] and row["next_check"] and row["obstacle"], key)
        for related in row["related_only"].split():
            require(records[related]["sha256"], (key, related))
    if originals:
        for name in ("catalog.csv", "sections.csv", "reading.csv", "gaps.csv", "reviewed.csv"):
            require((originals / name).read_bytes() == (ARCHIVE / name).read_bytes(), name)
    print(f"{len(sections)} section entries, {len(gaps)} source gaps.")
    for p in ARCHIVE.glob("*.md"):
        for u in re.findall(r"\]\(([^)]+)\)", p.read_text()):
            if not u.startswith("https://"):
                require((p.parent / u).is_file(), (p.name, u))
    require(all(p.suffix in (".md",".csv") for p in ARCHIVE.rglob("*") if p.is_file()), "Public file type")
    index = json.loads((ROOT / "research-index.json").read_text())
    require({item["name_zh"] for item in index["priorities"] if item["level"]=="P0"}
            >= {"股票数据库", "五位投资人文献档案"}, "Priority")
    print(f"{len(records)} entries, {len(hashes)} distinct files, {len(records)-len(hashes)} leads, "
          f"{len(reading)} references. Original file verification: {bool(originals)}.")
    print(dict(Counter(r["relation"] for r in reading)))


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) == 2 else None)
