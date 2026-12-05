"""抽样调查 WikiPali 上现有的缅文 nissaya（channel type=nissaya, lang=my）。

步骤：
  1. wikipali books --json            → 全部书（按 CST book 号去重）
  2. wikipali toc --json <book:para>  → 每本书的目录段号
  3. 在目录段号中均匀取 SAMPLES 个点（段号+1，避开标题段），wikipali versions --json
     → 收集 type=nissaya 且 lang 以 my 开头的 channel，记录命中的段号
  4. 每个 (book, channel) 取 1–2 个命中段落的正文样本：wikipali get --channel

API 返回缓存在 work/wikipali/cache/，可断点续跑。
输出：
  reports/wikipali_nissaya_channels.tsv   book × channel 覆盖表（抽样命中数/抽样数）
  work/wikipali/samples/<book>_<channel>.txt  正文样本
用法：python3 -I analysis/wikipali_nissaya_survey.py
"""
import concurrent.futures as cf
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "work/wikipali/cache"
SAMPLE_DIR = ROOT / "work/wikipali/samples"
SAMPLES = 10
WORKERS = 3


def wp(*args):
    key = hashlib.md5(" ".join(args).encode()).hexdigest()
    fp = CACHE / f"{key}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    for attempt in range(3):
        r = subprocess.run(["wikipali", *args, "--json"], capture_output=True, text=True, timeout=120)
        if r.returncode == 0:
            try:
                data = json.loads(r.stdout)
            except json.JSONDecodeError:
                data = None
            if data is not None:
                fp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                return data
    print("FAIL", args, r.stderr[:200], file=sys.stderr)
    return None


def is_my_nissaya(c):
    return c.get("type") == "nissaya" and str(c.get("lang", "")).lower().startswith("my")


def survey_book(entry):
    book, para = entry["book"], entry["paragraph"]
    toc = wp("toc", f"{book}:{para}") or []
    paras = sorted({t["paragraph"] for t in toc if t.get("book") == book}) or [para]
    if len(paras) > SAMPLES:
        step = (len(paras) - 1) / (SAMPLES - 1)
        paras = [paras[round(i * step)] for i in range(SAMPLES)]
    pts = [p + 1 for p in paras]
    found = {}
    for p in pts:
        for c in wp("versions", f"{book}:{p}") or []:
            if is_my_nissaya(c):
                f = found.setdefault(c["uid"], {"name": c.get("name"), "owner": (c.get("studio") or {}).get("nickName"),
                                                "summary": (c.get("summary") or "").replace("\n", " ")[:200], "hits": []})
                f["hits"].append(p)
    return book, entry, pts, found


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    books = wp("books") or []
    seen, entries = {}, []
    for b in sorted(books, key=lambda x: (x["book"], x["paragraph"])):
        if b["book"] not in seen:
            seen[b["book"]] = []
            entries.append(b)
        seen[b["book"]].append(b.get("toc") or b.get("title"))
    print("books", len(entries), file=sys.stderr)
    rows = []
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for book, entry, pts, found in ex.map(survey_book, entries):
            titles = " / ".join(seen[book])
            print(book, titles[:60], len(found), file=sys.stderr)
            if not found:
                rows.append([book, titles, len(pts), "", "", "", 0, "", ""])
            for uid, f in found.items():
                rows.append([book, titles, len(pts), uid, f["name"], f["owner"], len(f["hits"]),
                             ",".join(map(str, f["hits"])), f["summary"]])
                sp = SAMPLE_DIR / f"{book}_{uid}.txt"
                if not sp.exists():
                    out = []
                    for p in f["hits"][:2]:
                        d = wp("get", f"{book}:{p}", "--channel", uid)
                        out.append(f"## {book}:{p}\n{json.dumps(d, ensure_ascii=False, indent=1)}")
                    sp.write_text("\n\n".join(out), encoding="utf-8")
    (ROOT / "reports").mkdir(exist_ok=True)
    with open(ROOT / "reports/wikipali_nissaya_channels.tsv", "w", encoding="utf-8") as f:
        f.write("book\t书名\t抽样段数\tchannel\tchannel名\t所有者\t命中段数\t命中段号\t简介\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")


if __name__ == "__main__":
    main()
