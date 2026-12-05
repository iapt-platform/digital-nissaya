"""把 reports/*.tsv 汇总成 markdown 表格片段，供 reports/版本比对报告.md 引用。
输出 work/report_tables/{bio,wikipali_nissaya,wikipali_rename,quality,completion}.md
用法：python3 -I analysis/build_report_tables.py
"""
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "work/report_tables"


def tsv(name):
    return list(csv.DictReader(open(ROOT / "reports" / name, encoding="utf-8"), delimiter="\t"))


def md(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("-" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def wp_ver(x):
    """不确定且不是“X?”形式的，不显示版本名，避免误导"""
    v = x["推断版本"]
    if x["置信度"] == "不确定" and not v.endswith("?"):
        return "—"
    return v or "—"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = json.loads((ROOT / "palimyanmarpitaka/nissaya_downloads.json").read_text(encoding="utf-8"))
    title = {b["id"]: b["title"] for b in d["books"]}
    em = tsv("edition_map.tsv")
    q = {x["bio"]: x for x in tsv("bio_vs_pmp_quality.tsv")}
    bp = {x["bio"]: x for x in tsv("bio_vs_pmp.tsv") if x["名次"] == "1"}
    rows = []
    for x in em:
        if x["来源"] != "bio":
            continue
        base = x["对应pmp基础本"][4:] if x["对应pmp基础本"].startswith("pmp/") else ""
        work = title.get(base) or x["题名"]
        ver = x["推断版本"] if x["置信度"] != "未匹配" else "—"
        tgt = bp.get(x["id"], {})
        if not base and tgt:
            near = f"最接近 {tgt['目标'].split('/')[-1][:30]}（{tgt['bio⊂目标']}）"
        else:
            near = ""
        qq = q.get(x["id"])
        diff = ""
        if qq:
            diff = f"{(int(qq['bio差异字数']) + int(qq['pmp差异字数'])) / (int(qq['bio字数']) + int(qq['pmp字数'])):.2%}"
        rows.append([x["id"], work, base or near, ver, x["得分"], x["置信度"], diff])
    (OUT / "bio.md").write_text(md(["bio", "典籍（缅）", "网站基础本", "推断版本", "得分", "置信度", "与基础本字差异率"], rows), encoding="utf-8")

    wm = tsv("wikipali_edition_map.tsv")
    rows = [[x["book"], x["para"], x["书名"], x["progress"], x["样本章节数"], x["最佳匹配"].split("/")[-1][:34], x["包含度"],
             wp_ver(x), x["置信度"]] for x in wm if x["channel名"] in ("နိဿယ", "nissaya", "နိဿယ-2", "similar nissaya-谢卿")]
    (OUT / "wikipali_nissaya.md").write_text(md(["book", "para", "书名", "完成度", "样本章节", "最佳匹配", "包含度", "推断版本", "置信度"], rows), encoding="utf-8")

    rows = [[x["channel名"], x["book"], x["书名"], x["progress"], wp_ver(x), x["置信度"], x["最佳匹配"].split("/")[-1][:34], x["包含度"]]
            for x in wm if x["channel名"] not in ("နိဿယ", "nissaya", "နိဿယ-2", "similar nissaya-谢卿")]
    (OUT / "wikipali_named.md").write_text(md(["channel名", "book", "书名", "完成度", "推断版本", "置信度", "最佳匹配", "包含度"], rows), encoding="utf-8")

    rows = [[x["book"], x["书名"], x["channel名"], x["progress"], x["版本"], x["版本置信度"], x["候选文本"]] for x in tsv("completion_candidates.tsv")]
    (OUT / "completion.md").write_text(md(["book", "书名", "channel", "完成度", "版本", "置信度", "可用于补全的文本"], rows), encoding="utf-8")


if __name__ == "__main__":
    main()
