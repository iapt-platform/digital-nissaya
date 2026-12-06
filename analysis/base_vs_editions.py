"""palimyanmarpitaka 基础本（无版本标签，≈ bio）↔ 同一典籍各版本本子 的全文包含度，推断基础本版本。

版本本子的标签来自 nissaya_editions.json（label），与 nissaya-app manifest 的版本名同源，
并已由截图匹配验证（reports/screenshot_match.tsv）。
包含度用 8-gram 哈希抽样（同 doc_overlap.py）。
另外算基础本 ↔ 全部版本本子（不限同一典籍），以发现分册方式不同的情形。
输出：reports/base_vs_editions.tsv
用法：python3 -I analysis/base_vs_editions.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from doc_overlap import sig  # noqa: E402
from match_screenshots import ROOT  # noqa: E402


def main():
    d = json.loads((ROOT / "palimyanmarpitaka/nissaya_downloads.json").read_text(encoding="utf-8"))
    ed = json.loads((ROOT / "palimyanmarpitaka/nissaya_editions.json").read_text(encoding="utf-8"))
    label = {e["file"]: e.get("label", "") for v in ed.values() for e in v}
    books = {b["id"]: b for b in d["books"]}
    sigs = {i: sig(ROOT / f"palimyanmarpitaka/raw/{i}.html") for i in books}
    bases = [i for i, b in books.items() if "edition_of" not in b]
    edits = [i for i, b in books.items() if "edition_of" in b]
    with open(ROOT / "reports/base_vs_editions.tsv", "w", encoding="utf-8") as f:
        f.write("基础本\t题名\t名次\t版本本子\t版本标签\t同一典籍\t基础本⊂版本\t版本⊂基础本\n")
        for i in bases:
            a, _ = sigs[i]
            sc = []
            for j in edits:
                b, _ = sigs[j]
                inter = len(a & b)
                if inter:
                    sc.append((inter / max(len(a), 1), inter / max(len(b), 1), j))
            sc.sort(key=lambda x: -max(x[0], x[1]))
            for r, (ab, ba, j) in enumerate(sc[:4], 1):
                same = "Y" if books[j].get("edition_of") == i else ""
                f.write(f"{i}\t{books[i]['title']}\t{r}\t{j}\t{label.get(j, '')}\t{same}\t{ab:.3f}\t{ba:.3f}\n")
            print(i, sc[0][2] if sc else "-", file=sys.stderr)


if __name__ == "__main__":
    main()
