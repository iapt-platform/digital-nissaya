"""为 progress 章节表里缺样本的 WikiPali channel 补抽正文样本。

v2/progress 的章节表不全（如 146、163、214 等书无记录），这些 channel 在 wikipali_vs_corpus 里没有样本。
这里对“有实际内容（完成度 ≥ MIN_PROGRESS）却无样本”的 channel × 一级章节，按该书目录在章节范围内
均匀取段落，用 wikipali get --channel 取正文，凑够约 TARGET 字为止（只抽样，不全量）。
输出：work/wikipali/extra_samples.json  {"channel|book:para": "样本文本"}
用法：python3 -I analysis/wikipali_extra_samples.py
"""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wikipali_nissaya_survey import CACHE, ROOT, wp  # noqa: E402

MIN_PROGRESS = 0.1
TARGET = 8000
MAX_PARAS = 40


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    have = {(x["channel"], x["book"], x["para"]) for x in
            csv.DictReader(open(ROOT / "reports/wikipali_edition_map.tsv", encoding="utf-8"), delimiter="\t")}
    todo = [x for x in csv.DictReader(open(ROOT / "reports/wikipali_nissaya_progress.tsv", encoding="utf-8"), delimiter="\t")
            if x["channel"] and float(x["progress"] or 0) >= MIN_PROGRESS and (x["channel"], x["book"], x["para"]) not in have]
    books = json.loads((ROOT / "work/wikipali/books.json").read_text(encoding="utf-8"))
    starts = sorted((b["book"], b["paragraph"]) for b in books)
    out = {}
    for x in todo:
        book, para = int(x["book"]), int(x["para"])
        nxt = next((p for b, p in starts if b == book and p > para), 10 ** 9)
        toc = wp("toc", f"{book}:{para}") or []
        paras = sorted({t["paragraph"] for t in toc if t.get("book") == book and para <= t["paragraph"] < nxt})
        if len(paras) > MAX_PARAS:
            step = (len(paras) - 1) / (MAX_PARAS - 1)
            paras = [paras[round(i * step)] for i in range(MAX_PARAS)]
        text = []
        for p in paras:
            for q in range(p + 1, p + 6):  # 目录段之后几段；跳过只有标题（**…**）或过短的内容
                d = wp("get", f"{book}:{q}", "--channel", x["channel"]) or []
                got = [s.get("content") or "" for s in (d if isinstance(d, list) else [])]
                got = [c for c in got if len(c) > 60 and not c.strip().startswith("**")]
                text += got
                if got:
                    break
            if sum(map(len, text)) >= TARGET:
                break
        key = f"{x['channel']}|{book}:{para}"
        out[key] = "\n".join(text)
        print(key, x["channel名"], len(out[key]), file=sys.stderr)
    (ROOT / "work/wikipali/extra_samples.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
