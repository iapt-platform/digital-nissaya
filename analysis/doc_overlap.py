"""bio 文件 ↔ palimyanmarpitaka 文件 的文本包含度（按哈希抽样的字符 n-gram）。

对每个文件取归一化文本的 8-gram，只保留 hash % MOD == 0 的那部分（两边抽样一致，
因此包含度可估计）。包含度 A→B = |S_A ∩ S_B| / |S_A|。

输出 reports/bio_vs_pmp.tsv：每个 bio 文件的前 3 个最佳匹配，及反向包含度。
用法：python3 -I analysis/doc_overlap.py
"""
import pathlib
import sys
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from match_screenshots import ROOT, load_corpus_text, norm_chars  # noqa: E402

N, MOD = 8, 32


def sig(path, n=None):
    n = n or N
    s = norm_chars(load_corpus_text(path))
    out = set()
    for i in range(len(s) - n + 1):
        g = s[i:i + n]
        h = zlib.crc32(g.encode("utf-8"))
        if h % MOD == 0:
            out.add(h)
    return out, len(s)


def main():
    targets = {}
    for p in sorted((ROOT / "palimyanmarpitaka/raw").glob("*.html")):
        targets["pmp/" + p.stem] = sig(p)
    for p in sorted((ROOT / "html-nissaya").rglob("*.md")):
        if p.name not in ("readme.md", "ocr-toc.md"):
            targets["old/" + str(p.relative_to(ROOT / "html-nissaya"))] = sig(p)
    print("targets", len(targets), file=sys.stderr)
    with open(ROOT / "reports/bio_vs_pmp.tsv", "w", encoding="utf-8") as f:
        f.write("bio\tbio字数\t名次\t目标\t目标字数\tbio⊂目标\t目标⊂bio\n")
        for p in sorted((ROOT / "bio/NsyUni").glob("*.txt")):
            a, la = sig(p)
            scores = []
            for k, (b, lb) in targets.items():
                inter = len(a & b)
                if inter:
                    scores.append((inter / max(len(a), 1), inter / max(len(b), 1), k, lb))
            scores.sort(reverse=True)
            for r, (ab, ba, k, lb) in enumerate(scores[:3], 1):
                f.write(f"{p.stem}\t{la}\t{r}\t{k}\t{lb}\t{ab:.3f}\t{ba:.3f}\n")
            print(p.stem, scores[0][2] if scores else "-", file=sys.stderr)


if __name__ == "__main__":
    main()
