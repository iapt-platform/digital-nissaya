"""WikiPali 上每本书（books 的一级章节）的缅文 nissaya channel 及完成度。

  1. wikipali books --json                         → 281 个一级章节 (book, paragraph)
  2. GET https://next.wikipali.cc/api/v3/tipitaka-chapter-channels/{book}/{para}?per_page=200
     → 该章节上每个 channel 的 progress（0–1，一级章节整体完成度）
  3. 保留 channel.type == nissaya 且 lang 以 my 开头的

API 返回缓存在 work/wikipali/chapter-channels/，可断点续跑。
输出：reports/wikipali_nissaya_progress.tsv
用法：python3 -I analysis/wikipali_nissaya_progress.py
"""
import concurrent.futures as cf
import json
import pathlib
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "work/wikipali/chapter-channels"
API = "https://next.wikipali.cc/api/v3/tipitaka-chapter-channels/{book}/{para}?per_page=200&page={page}"


def fetch(book, para):
    fp = CACHE / f"{book}_{para}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows, page = [], 1
    while True:
        for attempt in range(3):
            try:
                with urllib.request.urlopen(API.format(book=book, para=para, page=page), timeout=120) as r:
                    d = json.load(r)
                break
            except Exception as e:  # noqa: BLE001
                print("retry", book, para, e, file=sys.stderr)
                time.sleep(3)
        else:
            return None
        rows += d.get("data") or []
        meta = d.get("meta") or {}
        if page >= int(meta.get("last_page") or 1):
            break
        page += 1
    for x in rows:
        x.pop("progress_line", None)
        (x.get("studio") or {}).pop("avatar", None)
    fp.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return rows


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    books = json.loads(subprocess.run(["wikipali", "books", "--json"], capture_output=True, text=True, check=True).stdout)
    books.sort(key=lambda b: (b["book"], b["paragraph"]))
    with cf.ThreadPoolExecutor(4) as ex:
        results = list(ex.map(lambda b: fetch(b["book"], b["paragraph"]), books))
    (ROOT / "reports").mkdir(exist_ok=True)
    n_ch = 0
    with open(ROOT / "reports/wikipali_nissaya_progress.tsv", "w", encoding="utf-8") as f:
        f.write("book\tpara\t书名\ttags\tchannel\tchannel名\t所有者\tprogress\t更新\n")
        for b, rows in zip(books, results):
            if rows is None:
                f.write(f"{b['book']}\t{b['paragraph']}\t{b.get('toc')}\t\tFETCH_FAILED\t\t\t\t\n")
                continue
            ns = [x for x in rows if (x.get("channel") or {}).get("type") == "nissaya"
                  and str((x.get("channel") or {}).get("lang", "")).lower().startswith("my")]
            tags = ",".join(b.get("tags") or [])
            if not ns:
                f.write(f"{b['book']}\t{b['paragraph']}\t{b.get('toc')}\t{tags}\t\t\t\t0\t\n")
            for x in sorted(ns, key=lambda x: -(x.get("progress") or 0)):
                n_ch += 1
                f.write("\t".join(map(str, [b["book"], b["paragraph"], b.get("toc"), tags, x["channel"]["id"],
                                            x["channel"].get("name"), (x.get("studio") or {}).get("nickName"),
                                            round(x.get("progress") or 0, 3), x.get("updated_at")])) + "\n")
    print(f"chapters={len(books)} nissaya-rows={n_ch}", file=sys.stderr)


if __name__ == "__main__":
    main()
