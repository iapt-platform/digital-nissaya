"""段落级释文对照：判断两个 nissaya 文本是否同一版本（补充 n-gram 包含度在“相近”区间的判定）。

从文本 A 均匀取 N 处，每处取一个较长的巴利词作锚点（nissaya 里巴利词后跟 ၊ 或 = 或 ~），
在文本 B 中找到同一锚点（多处时取最相似的一处），比较锚点后 150 字释文（归一化后）的 difflib 相似度。
取各处中位数：同一版本 ≥ 0.75；不同版本一般 ≤ 0.55。
用法：python3 -I analysis/passage_check.py A B [B2 ...]   （A/B 为 palimyanmarpitaka id 或 bio 编号如 bio:064）
     python3 -I analysis/passage_check.py --all           对所有版本未定的基础本 / bio 跑一遍，输出 reports/passage_check.tsv
"""
import csv
import difflib
import html
import json
import pathlib
import re
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
N = 12
WIN = 150
SEP = re.compile(r"\s*[၊=~]\s*")


def text(i):
    if i.startswith("bio:"):
        s = (ROOT / f"bio/NsyUni/{i[4:]}.txt").read_text(encoding="utf-8").replace("~", " ၊ ")
    else:
        s = (ROOT / f"palimyanmarpitaka/raw/{i}.html").read_text(encoding="utf-8")
        s = re.sub(r"<head.*?</head>", "", s, flags=re.S)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    s = re.sub(r"\(နှာ-[^)]*\)|\[စာမျက်နှာ-[^\]]*\]|\(နိဿယစာအုပ်[^)]*\)", " ", s)
    return re.sub(r"\s+", " ", s.replace("၀", "ဝ"))


def norm(s):
    return re.sub(r"[^က-ဿၐ-႟]", "", s.replace("ါ", "ာ"))


def anchors(t):
    """(位置, 锚点词)：后面紧跟 ၊ / = / ~ 的长巴利词"""
    out = []
    for m in re.finditer(r"([က-႟]{9,}) ?[၊=]", t):
        out.append((m.end(), m.group(1)))
    return out


def compare(a, b):
    A, B = text(a), text(b)
    an = anchors(A)
    if len(an) < N:
        return None, 0
    step = len(an) // (N + 1)
    scores = []
    for k in range(1, N + 1):
        pos, w = an[k * step]
        ga = norm(A[pos:pos + WIN])
        best = None
        for m in re.finditer(re.escape(w), B):
            gb = norm(B[m.end():m.end() + WIN + 20])
            r = difflib.SequenceMatcher(None, ga, gb[:len(ga) + 10], autojunk=False).ratio()
            best = r if best is None or r > best else best
            if best > 0.95:
                break
        if best is not None:
            scores.append(best)
    if len(scores) < N // 2:
        return None, len(scores)
    return round(statistics.median(scores), 3), len(scores)


def run_all():
    d = json.loads((ROOT / "palimyanmarpitaka/nissaya_downloads.json").read_text(encoding="utf-8"))
    ed = json.loads((ROOT / "palimyanmarpitaka/nissaya_editions.json").read_text(encoding="utf-8"))
    label = {e["file"]: e.get("label", "") for v in ed.values() for e in v}
    books = {b["id"]: b for b in d["books"]}
    edits = {}
    for i, b in books.items():
        if "edition_of" in b:
            edits.setdefault(b["edition_of"], []).append(i)
    bf = {x["基础本"]: x for x in csv.DictReader(open(ROOT / "reports/base_edition_final.tsv", encoding="utf-8"), delimiter="\t")}
    em = [x for x in csv.DictReader(open(ROOT / "reports/edition_map.tsv", encoding="utf-8"), delimiter="\t") if x["来源"] == "bio"]
    jobs = []
    for b, x in bf.items():
        if x["依据"] != "截图确认" and x["依据"] != "全文比对" and b in edits:
            jobs.append((b, edits[b]))
    for x in em:
        if not x["对应pmp基础本"] and x["置信度"] in ("相近版本(存疑)", "未匹配"):
            src = x["依据文件"]
            w = books.get(src, {}).get("edition_of", src)
            if w in edits:
                jobs.append(("bio:" + x["id"], edits[w]))
    with open(ROOT / "reports/passage_check.tsv", "w", encoding="utf-8") as f:
        f.write("文本\t对照本子\t版本标签\t释文相似度中位数\t有效锚点数\n")
        for a, bs in jobs:
            for b in bs:
                s, n = compare(a, b)
                f.write(f"{a}\t{b}\t{label.get(b, '')}\t{s}\t{n}\n")
                f.flush()
                print(a, b, label.get(b, ""), s, n, file=sys.stderr)


if __name__ == "__main__":
    if sys.argv[1:] == ["--all"]:
        run_all()
    else:
        for b in sys.argv[2:]:
            print(sys.argv[1], b, *compare(sys.argv[1], b))
