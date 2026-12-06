"""WikiPali 缅文 nissaya channel 样本 ↔ bio / palimyanmarpitaka 文本比对，用来推断版本。

样本：work/wikipali/progress_chapters.json 中每个子章节的 summary（章节开头约 300 字），
按 (channel, 所属一级章节) 归组。一级章节来自 wikipali books（book, paragraph），
子章节按段号归入其前最近的一级章节。
比对：样本的全部 8-gram（归一化后）在每个语料文件中出现的比例（包含度）。

输出：reports/wikipali_vs_corpus.tsv  每组样本的前 5 个最佳匹配
     work/wikipali_vs_corpus_all.tsv  每组样本 × 每个文件 包含度 ≥ 0.2 的全部得分
用法：python3 -I analysis/wikipali_vs_corpus.py
"""
import bisect
import collections
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from match_screenshots import ROOT, corpus_files, load_corpus_text, norm_chars  # noqa: E402

N = 8


def main():
    books = json.loads(subprocess.run(["wikipali", "books", "--json"], capture_output=True, text=True, check=True).stdout)
    tops = collections.defaultdict(list)
    for b in books:
        tops[b["book"]].append((b["paragraph"], b.get("toc") or b.get("title")))
    for v in tops.values():
        v.sort()
    rows = json.loads((ROOT / "work/wikipali/progress_chapters.json").read_text(encoding="utf-8"))
    groups = collections.defaultdict(list)
    meta = {}
    for x in rows:
        t = tops.get(x["book"])
        if not t:
            continue
        i = max(bisect.bisect_right([p for p, _ in t], x["para"]) - 1, 0)
        key = (x["channel_id"], x["book"], t[i][0])
        groups[key].append(x["summary"] or "")
        meta[key] = (x["channel_name"], t[i][1])
    owner = collections.defaultdict(set)
    total = {}
    for key, sums in groups.items():
        sh = set()
        for s in sums:
            s = norm_chars(s)
            sh |= {s[i:i + N] for i in range(len(s) - N + 1)}
        total[key] = len(sh)
        for g in sh:
            owner[g].add(key)
    print(f"groups={len(groups)} shingles={len(owner)}", file=sys.stderr)

    best = collections.defaultdict(list)
    for src, path in corpus_files():
        s = norm_chars(load_corpus_text(path))
        hits = collections.defaultdict(set)
        get = owner.get
        for i in range(len(s) - N + 1):
            o = get(s[i:i + N])
            if o:
                g = s[i:i + N]
                for k in o:
                    hits[k].add(g)
        rel = str(path.relative_to(ROOT))
        for k, gs in hits.items():
            best[k].append((len(gs) / max(total[k], 1), src, rel))
        print("done", rel, file=sys.stderr)

    with open(ROOT / "work/wikipali_vs_corpus_all.tsv", "w", encoding="utf-8") as f:
        f.write("channel\tbook\tpara\t样本shingle数\t来源\t文件\t包含度\n")
        for key, lst in best.items():
            for score, src, rel in lst:
                if score >= 0.2:
                    f.write(f"{key[0]}\t{key[1]}\t{key[2]}\t{total[key]}\t{src}\t{rel}\t{round(score, 3)}\n")
    with open(ROOT / "reports/wikipali_vs_corpus.tsv", "w", encoding="utf-8") as f:
        f.write("channel\tchannel名\tbook\tpara\t书名\t样本章节数\t样本shingle数\t名次\t来源\t文件\t包含度\n")
        for key in sorted(groups, key=lambda k: (k[1], k[2], k[0])):
            name, title = meta[key]
            cands = sorted(best.get(key, []), reverse=True)[:5] or [(0, "", "")]
            for r, (score, src, rel) in enumerate(cands, 1):
                f.write("\t".join(map(str, [key[0], name, key[1], key[2], title, len(groups[key]), total[key],
                                            r, src, rel, round(score, 3)])) + "\n")


if __name__ == "__main__":
    main()
