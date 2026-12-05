"""把 nissaya-app 截图的 OCR 文本与各电子文本库做字符 n-gram 匹配。

输入：
  work/ocr/<子目录>/<名>_p1.txt / _p2.txt   （analysis/ocr_screenshots.sh 产出）
  nissaya-app/manifest.tsv
  语料：bio/NsyUni/*.txt、palimyanmarpitaka/raw/*.html、html-nissaya/**/*.md
输出：
  work/match_hits.tsv   每张截图 × 每个语料文件的命中（只保留 ≥ MIN_HITS）
  reports/screenshot_match.tsv  每本 PDF 的最佳匹配（前 5 名）

用法：python3 -I analysis/match_screenshots.py
"""
import collections
import html
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
N = 6
MIN_HITS = 8
BIN = 2500  # 约一页纸本的归一化字符数

# --- 归一化：只留缅文字母/符号，抹平 OCR 常见混淆 ---------------------------
_KEEP = re.compile(r"[က-္်-ဿၐ-႟]")
_TRANS = str.maketrans({
    "ါ": "ာ",  # ါ → ာ
    "၀": "ဝ",  # ၀(数字零) → ဝ
    "၇": "ရ",  # ၇ → ရ
    "ေ": "",        # ေ 位置在 Zawgyi/OCR 中常乱，干脆去掉
    "့": "",        # ့
    "း": "",        # း
    "ံ": "",        # ံ
})


def norm_chars(s: str) -> str:
    s = unicodedata.normalize("NFC", s).translate(_TRANS)
    return "".join(_KEEP.findall(s))


# 页码标记 → 归一化文本中的偏移
PAGE_RES = [
    ("nsy", re.compile(r"\(နိဿယစာအုပ် စာမျက်နှာ\s*([၀-၉0-9]+)\)")),
    ("pali", re.compile(r"\[စာမျက်နှာ-([၀-၉0-9]+)\]")),
    ("bio", re.compile(r"\(နှာ\s*-\s*([၀-၉0-9]+)\)")),
]
MY2AR = str.maketrans("၀၁၂၃၄၅၆၇၈၉", "0123456789")


def load_corpus_text(path: pathlib.Path) -> str:
    s = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".html":
        s = re.sub(r"<(script|style|head)\b.*?</\1>", " ", s, flags=re.S)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return s


def norm_with_pages(raw: str):
    """返回 (归一化串, [(偏移, 类型, 页码)])"""
    markers = []
    for kind, rx in PAGE_RES:
        for m in rx.finditer(raw):
            markers.append((m.start(), kind, int(m.group(1).translate(MY2AR))))
    markers.sort()
    out, pages, last = [], [], 0
    pos = 0
    for start, kind, pg in markers:
        out.append(norm_chars(raw[last:start]))
        pos += len(out[-1])
        pages.append((pos, kind, pg))
        last = start
    out.append(norm_chars(raw[last:]))
    return "".join(out), pages


def page_at(pages, off):
    cur = {}
    for p, kind, pg in pages:
        if p > off:
            break
        cur[kind] = pg
    return ";".join(f"{k}={v}" for k, v in sorted(cur.items()))


def corpus_files():
    for p in sorted((ROOT / "bio/NsyUni").glob("*.txt")):
        yield "bio", p
    for p in sorted((ROOT / "palimyanmarpitaka/raw").glob("*.html")):
        yield "pmp", p
    for p in sorted((ROOT / "html-nissaya").rglob("*.md")):
        if p.name not in ("readme.md", "ocr-toc.md"):
            yield "pmp_old", p


def main():
    # 1. 截图 shingles
    manifest = {}
    with open(ROOT / "nissaya-app/manifest.tsv", encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            row = dict(zip(head, line.rstrip("\n").split("\t")))
            key = row["封面图1"][: -len("_p1.png")]
            manifest[key] = row
    shingle_owner = collections.defaultdict(set)
    total = {}
    for key in manifest:
        txt = ""
        for pg in ("_p1.txt", "_p2.txt"):
            fp = ROOT / "work/ocr" / (key + pg)
            if fp.exists():
                txt += fp.read_text(encoding="utf-8") + "\n"
        s = norm_chars(txt)
        sh = {s[i:i + N] for i in range(len(s) - N + 1)}
        total[key] = len(sh)
        for g in sh:
            shingle_owner[g].add(key)
    # 太常见的 shingle（如 နမောတဿ）出现在很多截图里，去掉
    common = {g for g, o in shingle_owner.items() if len(o) > 15}
    for g in common:
        del shingle_owner[g]
    print(f"screenshots={len(total)} shingles={len(shingle_owner)} dropped_common={len(common)}", file=sys.stderr)

    # 2. 扫语料
    out_hits = open(ROOT / "work/match_hits.tsv", "w", encoding="utf-8")
    out_hits.write("截图\t来源\t文件\t命中\t截图shingle数\t比例\t命中处页码\t文件内位置%\n")
    best = collections.defaultdict(list)
    for src, path in corpus_files():
        raw = load_corpus_text(path)
        s, pages = norm_with_pages(raw)
        # 按 BIN 字符分桶，计分取相邻两桶命中的不同 shingle 数（局部窗口），抑制大文件的偶然命中
        bins = collections.defaultdict(lambda: collections.defaultdict(set))
        get = shingle_owner.get
        for i in range(len(s) - N + 1):
            owners = get(s[i:i + N])
            if owners:
                g = s[i:i + N]
                b = i // BIN
                for k in owners:
                    bins[k][b].add(g)
        rel = str(path.relative_to(ROOT))
        for k, bk in bins.items():
            best_n, best_b = 0, 0
            for b, gs in bk.items():
                n = len(gs | bk.get(b + 1, set()))
                if n > best_n:
                    best_n, best_b = n, b
            if best_n < MIN_HITS:
                continue
            o = best_b * BIN
            ratio = best_n / max(total[k], 1)
            row = (k, src, rel, best_n, total[k], round(ratio, 3), page_at(pages, o + BIN // 2), round(100 * o / max(len(s), 1), 1))
            out_hits.write("\t".join(map(str, row)) + "\n")
            best[k].append(row)
        print(f"done {rel} len={len(s)}", file=sys.stderr)
    out_hits.close()

    # 3. 汇总
    (ROOT / "reports").mkdir(exist_ok=True)
    with open(ROOT / "reports/screenshot_match.tsv", "w", encoding="utf-8") as f:
        f.write("目录\tid\t版本名(缅)\t所注典籍(缅)\t总页数\tpdf\t截图shingle数\t名次\t来源\t文件\t比例\t命中处页码\t文件内位置%\n")
        for key, row in manifest.items():
            cands = sorted(best.get(key, []), key=lambda r: -r[5])[:5] or [None]
            for rank, c in enumerate(cands, 1):
                base = [row["目录"], row["id"], row["版本名(缅)"], row["所注典籍(缅)"], row["总页数"], row["pdf"], str(total[key]), str(rank)]
                extra = [c[1], c[2], str(c[5]), c[6], str(c[7])] if c else ["", "", "", "", ""]
                f.write("\t".join(base + extra) + "\n")


if __name__ == "__main__":
    main()
