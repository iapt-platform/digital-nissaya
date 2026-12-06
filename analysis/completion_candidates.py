"""WikiPali 完成度偏低、且 bio / palimyanmarpitaka 有同版本文本的章节 → 补全候选。

输入：reports/wikipali_edition_map.tsv、reports/edition_map.tsv
规则：progress < 0.9，版本推断置信度为 确定/很可能；
     候选文本 = 样本最佳匹配文件 + 与其同一版本的 bio 文件（edition_map 中 推断版本相同且为同一版本/很可能同一版本、依据文件相同）。
输出：reports/completion_candidates.tsv
用法：python3 -I analysis/completion_candidates.py
"""
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    em = list(csv.DictReader(open(ROOT / "reports/edition_map.tsv", encoding="utf-8"), delimiter="\t"))
    by_file = {}
    for x in em:
        if x["置信度"] in ("同一版本", "很可能同一版本"):
            by_file.setdefault(x["依据文件"], []).append(("bio/" if x["来源"] == "bio" else "pmp/") + x["id"])
    rows = []
    for x in csv.DictReader(open(ROOT / "reports/wikipali_edition_map.tsv", encoding="utf-8"), delimiter="\t"):
        p = float(x["progress"] or 0)
        if p >= 0.9 or x["置信度"] not in ("确定", "很可能"):
            continue
        best = x["最佳匹配"]
        stem = pathlib.Path(best).stem
        cands = [("bio/" if best.startswith("bio/") else "pmp/") + stem]
        # 带标签本子 → 同版本的 bio/基础本；bio/基础本 → 其依据的带标签本子及同依据的其他文本
        src = next((e for e in em if ("bio/" + e["id"] if e["来源"] == "bio" else "pmp/" + e["id"]) == cands[0]), None)
        key = src["依据文件"] if src and src["置信度"] in ("同一版本", "很可能同一版本") else stem
        if key != stem:
            cands.append("pmp/" + key)
        cands += [c for c in by_file.get(key, []) if c not in cands]
        rows.append([x["book"], x["para"], x["书名"], x["channel名"], x["channel"], round(p, 3), x["推断版本"], x["置信度"],
                     x["包含度"], " ".join(cands)])
    with open(ROOT / "reports/completion_candidates.tsv", "w", encoding="utf-8") as f:
        f.write("book\tpara\t书名\tchannel名\tchannel\tprogress\t版本\t版本置信度\t样本包含度\t候选文本\n")
        for r in sorted(rows, key=lambda r: r[5]):
            f.write("\t".join(map(str, r)) + "\n")
    print(len(rows))


if __name__ == "__main__":
    main()
