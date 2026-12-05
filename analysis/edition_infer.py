"""汇总推断 bio / palimyanmarpitaka 基础本 / WikiPali channel 的版本名。

证据链：
  1. 截图（nissaya-app manifest 版本名）→ palimyanmarpitaka 带标签本子：验证 palimyanmarpitaka 版本标签可信
     （reports/screenshot_match.tsv）。
  2. 无标签文本（bio 文件、pmp 基础本）↔ 全部带标签本子 的全文包含度（20-gram 哈希抽样；
     20 字连续串必然跨入缅文释文，不同版本即使共用巴利原文也很难重合），
     按标签取最高分 s1，与次高的“其他标签”分 s2 比较（阈值由已知案例校准：同版本 0.5–0.7，异版本 ≤0.1）：
        同一版本       s1 ≥ 0.4 且 s1 - s2 ≥ 0.15
        很可能同一版本 s1 ≥ 0.3 且 s1 - s2 ≥ 0.1
        相近版本(存疑) 0.15 ≤ s1 < 0.3（释文措辞多处相同但非同一本，如修订本/同系传本）
        未匹配         s1 < 0.15（palimyanmarpitaka 没有该版本）
     分数取 max(A⊂B, B⊂A)（分册不同时单向包含度更有意义）。
  3. WikiPali channel 样本（reports/wikipali_vs_corpus.tsv）：最佳匹配若为带标签本子则取其标签；
     若为 bio / 基础本，则沿用 2 的推断结果。
输出：
  reports/edition_map.tsv           bio 文件与 pmp 基础本的版本推断
  reports/wikipali_edition_map.tsv  WikiPali 缅文 nissaya channel × 一级章节 的版本推断 + 完成度
用法：python3 -I analysis/edition_infer.py
"""
import collections
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from doc_overlap import sig  # noqa: E402
from match_screenshots import ROOT  # noqa: E402

PMP = ROOT / "palimyanmarpitaka"


def norm_label(s):
    """版本名归一：去掉‘မူ’、空白，(ပ)/(ဒု) 等册次保留"""
    s = re.sub(r"\s+", "", s or "")
    return s.replace("မူ", "")


def base_label(s):
    """去掉册次，只留版本名主体"""
    return re.sub(r"\(.*?\)", "", norm_label(s))


NGRAM = 20


def verdict(s1, s2):
    if s1 >= 0.4 and s1 - s2 >= 0.15:
        return "同一版本"
    if s1 >= 0.3 and s1 - s2 >= 0.1:
        return "很可能同一版本"
    if s1 >= 0.15:
        return "相近版本(存疑)"
    return "未匹配"


def main():
    d = json.loads((PMP / "nissaya_downloads.json").read_text(encoding="utf-8"))
    ed = json.loads((PMP / "nissaya_editions.json").read_text(encoding="utf-8"))
    label = {e["file"]: e.get("label", "") for v in ed.values() for e in v}
    books = {b["id"]: b for b in d["books"]}
    labelled = [i for i, b in books.items() if "edition_of" in b]
    bases = [i for i, b in books.items() if "edition_of" not in b]
    for i in bases:  # 基础本里少数自带标签（ဘာဋီ / မဟာစည်）
        if label.get(i) and label[i] != "မူလနိဿယ":
            labelled.append(i)

    print("signatures…", file=sys.stderr)
    S = {i: sig(PMP / f"raw/{i}.html", NGRAM)[0] for i in books}
    bio_files = sorted((ROOT / "bio/NsyUni").glob("*.txt"))
    for p in bio_files:
        S["bio/" + p.stem] = sig(p, NGRAM)[0]

    def infer(key, work=None):
        a = S[key]
        best = {}
        for j in labelled:
            b = S[j]
            inter = len(a & b)
            if not inter:
                continue
            sc = max(inter / max(len(a), 1), inter / max(len(b), 1))
            lb = base_label(label.get(j)) or j
            if sc > best.get(lb, (0, ""))[0]:
                best[lb] = (sc, j)
        ranked = sorted(best.items(), key=lambda kv: -kv[1][0])
        if not ranked:
            return None
        (lb1, (s1, j1)), rest = ranked[0], ranked[1:]
        s2, lb2 = (rest[0][1][0], rest[0][0]) if rest else (0.0, "")
        return dict(label=label.get(j1), file=j1, s1=round(s1, 3), s2=round(s2, 3), label2=lb2,
                    verdict=verdict(s1, s2))

    bio_pmp = {}
    for x in csv.DictReader(open(ROOT / "reports/bio_vs_pmp.tsv", encoding="utf-8"), delimiter="\t"):
        if x["名次"] == "1":
            bio_pmp[x["bio"]] = x

    rows = []
    inferred = {}
    for i in bases:
        r = infer(i)
        inferred["pmp/" + i] = r
        rows.append(["pmp基础本", i, books[i]["title"], "", "", r and r["label"], r and r["file"], r and r["s1"],
                     r and r["label2"], r and r["s2"], r and r["verdict"]])
    for p in bio_files:
        k = "bio/" + p.stem
        r = infer(k)
        bp = bio_pmp.get(p.stem, {})
        tgt = bp.get("目标", "")
        same_base = tgt.startswith("pmp/") and tgt[4:] in bases and float(bp.get("bio⊂目标", 0)) >= 0.8 \
            and float(bp.get("目标⊂bio", 0)) >= 0.8
        # bio 与基础本是同一文本时，二者版本推断合并：取分数更高的一方
        if same_base and inferred.get(tgt) and r and inferred[tgt]["s1"] > r["s1"]:
            r = inferred[tgt]
        inferred[k] = r
        title = re.sub(r"\s+", " ", p.read_text(encoding="utf-8")[:200].strip().splitlines()[0])[:40]
        rows.append(["bio", p.stem, title, tgt if same_base else "", f"{bp.get('bio⊂目标', '')}/{bp.get('目标⊂bio', '')}",
                     r and r["label"], r and r["file"], r and r["s1"], r and r["label2"], r and r["s2"], r and r["verdict"]])
    with open(ROOT / "reports/edition_map.tsv", "w", encoding="utf-8") as f:
        f.write("来源\tid\t题名\t对应pmp基础本\t包含度(双向)\t推断版本\t依据文件\t得分\t次高版本\t次高得分\t置信度\n")
        for r in rows:
            f.write("\t".join("" if v is None else str(v) for v in r) + "\n")

    # WikiPali
    prog = {}
    for x in csv.DictReader(open(ROOT / "reports/wikipali_nissaya_progress.tsv", encoding="utf-8"), delimiter="\t"):
        if x["channel"]:
            prog[(x["channel"], x["book"], x["para"])] = x["progress"]
    grp = collections.defaultdict(list)
    for x in csv.DictReader(open(ROOT / "reports/wikipali_vs_corpus.tsv", encoding="utf-8"), delimiter="\t"):
        grp[(x["channel"], x["book"], x["para"])].append(x)
    with open(ROOT / "reports/wikipali_edition_map.tsv", "w", encoding="utf-8") as f:
        f.write("channel\tchannel名\tbook\tpara\t书名\tprogress\t样本章节数\t最佳匹配\t包含度\t次佳匹配\t包含度2\t推断版本\t推断依据\t置信度\n")
        for k, xs in sorted(grp.items(), key=lambda kv: (int(kv[0][1]), int(kv[0][2]))):
            xs.sort(key=lambda x: int(x["名次"]))
            # 旧版 html-nissaya 是 palimyanmarpitaka 基础本的早期下载，不作为推断依据
            xs = [x for x in xs if not x["文件"].startswith("html-nissaya/")] or xs
            b1 = xs[0]
            b2 = next((x for x in xs[1:] if x["文件"] != b1["文件"]), None)
            f1 = b1["文件"]
            s1 = float(b1["包含度"] or 0)
            s2 = float(b2["包含度"]) if b2 else 0.0
            lab, why, conf = "", "", "不确定"
            stem = pathlib.Path(f1).stem
            if f1.startswith("palimyanmarpitaka/raw/") and stem in label and label[stem] != "မူလနိဿယ":
                lab, why = label[stem], "样本≈带标签本子"
            else:
                key = ("bio/" + stem) if f1.startswith("bio/") else ("pmp/" + stem)
                r = inferred.get(key)
                if r:
                    lab, why = r["label"], f"样本≈{key}，其版本推断={r['verdict']}"
            if lab:
                conf = "确定" if s1 >= 0.85 else ("很可能" if s1 >= 0.65 else "不确定")
                if "其版本推断=未匹配" in why or "其版本推断=相近" in why:
                    conf, lab = "不确定", lab + "?"
                elif "其版本推断=很可能" in why and conf == "确定":
                    conf = "很可能"
            f.write("\t".join(map(str, [k[0], b1["channel名"], k[1], k[2], b1["书名"], prog.get(k, ""), b1["样本章节数"],
                                        f1, s1, b2["文件"] if b2 else "", s2, lab, why, conf])) + "\n")

    # 截图验证：manifest 版本名 vs 命中文件标签
    agree = tot = 0
    for x in csv.DictReader(open(ROOT / "reports/screenshot_match.tsv", encoding="utf-8"), delimiter="\t"):
        if x["名次"] != "1" or not x["版本名(缅)"] or float(x["比例"] or 0) < 0.2:
            continue
        stem = pathlib.Path(x["文件"]).stem
        if stem in label and label[stem] != "မူလနိဿယ":
            tot += 1
            agree += base_label(label[stem]) in base_label(x["版本名(缅)"]) or base_label(x["版本名(缅)"]) in base_label(label[stem])
    print(f"screenshot→labelled file label agreement: {agree}/{tot}", file=sys.stderr)


if __name__ == "__main__":
    main()
