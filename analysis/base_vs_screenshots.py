"""用 nissaya-app 截图判定 palimyanmarpitaka 基础本的版本，并与全文比对结论合并。

做法：每张截图按其命中的带标签本子（edition_of）归到所属典籍；只用 OCR 可用的截图
（在自家 sheet 上得分 ≥ 0.15）。相对得分 = 截图在基础本上的得分 / 在自家 sheet 上的得分：
  ≥ 0.6 同版本；0.35–0.6 存疑；< 0.35 不同（或基础本缺该册开头，不能作为反证）。
综合：截图确认 > 全文比对（edition_map 中 同一版本/很可能同一版本）> 截图存疑 > 未知。

输入：work/match_hits.tsv（match_screenshots.py）、nissaya-app/manifest.tsv、reports/edition_map.tsv
输出：reports/base_vs_app_screenshots.tsv、reports/base_edition_final.tsv
用法：python3 -I analysis/base_vs_screenshots.py
"""
import collections
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    d = json.loads((ROOT / "palimyanmarpitaka/nissaya_downloads.json").read_text(encoding="utf-8"))
    books = {b["id"]: b for b in d["books"]}
    bases = {i for i, b in books.items() if "edition_of" not in b}
    man = {x["封面图1"][:-len("_p1.png")]: x
           for x in csv.DictReader(open(ROOT / "nissaya-app/manifest.tsv", encoding="utf-8"), delimiter="\t")}
    hits = collections.defaultdict(list)
    for x in csv.DictReader(open(ROOT / "work/match_hits.tsv", encoding="utf-8"), delimiter="\t"):
        hits[x["截图"]].append(x)

    def stem(x):
        return x["文件"].split("/")[-1].rsplit(".", 1)[0]

    res = collections.defaultdict(list)
    for k, xs in hits.items():
        lab = [x for x in xs if x["来源"] == "pmp" and "edition_of" in books.get(stem(x), {})]
        if not lab:
            continue
        t = max(lab, key=lambda x: float(x["比例"]))
        ts = float(t["比例"])
        if ts < 0.15:
            continue
        work = books[stem(t)]["edition_of"]
        if work not in bases:
            continue
        bs = max([float(x["比例"]) for x in xs if x["来源"] == "pmp" and stem(x) == work] or [0])
        m = man[k]
        res[work].append((round(bs / ts, 2), bs, ts, m["id"], m["版本名(缅)"] or k.split("/")[-1][:30]))

    with open(ROOT / "reports/base_vs_app_screenshots.tsv", "w", encoding="utf-8") as f:
        f.write("基础本\t题名\t截图id\tapp版本名\t截图在自家sheet得分\t截图在基础本得分\t相对得分\t判定\n")
        for w in sorted(bases):
            for r, bs, ts, i, v in sorted(res.get(w, []), reverse=True):
                j = "同版本" if r >= 0.6 else ("存疑" if r >= 0.35 else "不同版本")
                f.write(f"{w}\t{books[w]['title']}\t{i}\t{v}\t{ts}\t{bs}\t{r}\t{j}\n")

    em = {x["id"]: x for x in csv.DictReader(open(ROOT / "reports/edition_map.tsv", encoding="utf-8"), delimiter="\t")
          if x["来源"] == "pmp基础本"}
    with open(ROOT / "reports/base_edition_final.tsv", "w", encoding="utf-8") as f:
        f.write("基础本\t题名\t综合版本\t依据\t截图最佳(相对得分)\t全文比对(置信度,20字得分)\n")
        for b, e in em.items():
            s = sorted(res.get(b, []), reverse=True)
            s1 = s[0] if s else None
            txt = f"{e['推断版本']}({e['置信度']},{e['得分']})"
            shot = f"{s1[4]}({s1[3]},{s1[0]})" if s1 else "无可用截图"
            if s1 and s1[0] >= 0.6:
                final, why = s1[4], "截图确认"
            elif e["置信度"] in ("同一版本", "很可能同一版本"):
                final, why = e["推断版本"], "全文比对" + (f"；截图{s1[0]}（可能缺开头）" if s1 else "")
            elif s1 and s1[0] >= 0.35:
                final, why = s1[4] + "?", "截图存疑"
            else:
                final, why = "未知", "截图与全文均未确认"
            f.write("\t".join([b, e["题名"], final, why, shot, txt]) + "\n")


if __name__ == "__main__":
    main()
