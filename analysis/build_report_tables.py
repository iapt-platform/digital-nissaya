"""把 reports/*.tsv 汇总成 markdown 表格片段，供 reports/版本比对报告.md 引用。
输出 work/report_tables/{bio,wikipali_nissaya,wikipali_named,completion,missing}.md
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


# WikiPali 一级章节（books 的 book:paragraph）→ palimyanmarpitaka 文件 / bio 文件。
# 只列 WikiPali 上没有缅文 nissaya channel（各 channel 完成度 < 0.02）而另两个来源有文本的章节。
# 对应关系为人工核定（依据书名、分册与 palimyanmarpitaka 的巴利页范围）。
MISSING_MAP = {
    "10:2": (["annya_sadda_14_sheet418"], []),
    "13:2": (["annya_sadda_03_sheet507"], []),
    "15:2": (["annya_sadda_07_sheet404", "annya_sadda_07_sheet405"], []),
    "16:2": (["annya_sadda_08_sheet406", "annya_sadda_08_sheet407"], []),
    "17:2": (["annya_sadda_02_sheet506", "annya_sadda_02_sheet362", "annya_sadda_02_sheet363"], []),
    "69:3": (["mula_bi_07_02_sheet074"], []),
    "70:3": (["mula_bi_07_03_sheet075"], []),
    "71:3": (["mula_bi_07_04_sheet075"], []),
    "72:3": (["mula_bi_07_05_sheet075"], ["144"]),
    "78:3": (["mula_bi_06_01", "mula_bi_06_01_sheet070"], ["139"]),
    "79:3": (["mula_bi_06_02", "mula_bi_06_02_sheet071"], ["140"]),
    "80:3": (["mula_bi_06_03", "mula_bi_06_03_sheet071"], ["141"]),
    "81:3": (["mula_bi_07_01_sheet072", "mula_bi_07_01_sheet073", "mula_bi_07_01_sheet074"], ["142"]),
    "109:3": (["attha_ku_13_sheet150"], ["119"]),
    "112:4": ([], ["122"]),
    "118:3": ([], ["127"]),
    "119:3": ([], ["128"]),
    "147:3": (["mula_ku_15", "mula_ku_15_sheet053"], ["097"]),
    "156:3": (["mula_ku_02", "mula_ku_02_sheet037", "mula_ku_02_sheet523"], ["084"]),
    "178:2": (["annya_bi_05_sheet352", "annya_bi_05_sheet353", "annya_bi_05_bhasatika"], []),
    "187:3": (["tika_di_03_sheet526"], []),
    "206:717": (["tika_vi_03_sheet532", "tika_vi_03_sheet533"], []),
    "206:1753": (["tika_vi_03_sheet532", "tika_vi_03_sheet533"], []),
    "206:2154": (["tika_vi_03_sheet532", "tika_vi_03_sheet533"], []),
    "207:3": (["annya_vi_01_01_bhasatika"], []),
    "207:524": (["annya_vi_01_01_bhasatika"], []),
    "214:2162": (["mula_vi_02", "mula_vi_02_bhurakyi", "mula_vi_02_bhasatika"], ["002"]),
}
NOTES = {
    "72:3": "bio 144 为发趣第五册，分册对应待核",
    "80:3": "基础本与 bio 141 中混入一段藏释 nissaya",
    "112:4": "palimyanmarpitaka 无本生义注第三册（四集起）",
    "206:717": "Sāratthadīpanī 第三册覆盖大品至附随",
    "206:1753": "同上",
    "206:2154": "同上",
    "207:524": "Dvemātikā 同时注比丘、比丘尼戒本",
    "214:2162": "palimyanmarpitaka / bio 的波逸提根本含比丘尼分别；WikiPali 214:3 已有 Bhāsāṭīkā，但本章节无缅文 nissaya",
}


def load_base_final():
    return {x["基础本"]: x for x in csv.DictReader(open(ROOT / "reports/base_edition_final.tsv", encoding="utf-8"), delimiter="\t")}


def load_final():
    """reports/text_edition_final.tsv（edition_inventory.py 产出）：基础本 id / bio:NNN → (版本, 依据)"""
    return {x["文本"]: (x["版本"], x["依据"]) for x in csv.DictReader(open(ROOT / "reports/text_edition_final.tsv", encoding="utf-8"), delimiter="\t")}


FINAL = None


def bio_version(x, base_final=None):
    """返回 (版本, 依据)。证据优先级：段落释文对照 > 截图 > 20 字片段；bio 属于基础本时沿用基础本结论。"""
    global FINAL
    FINAL = FINAL or load_final()
    v, why = FINAL.get("bio:" + x["id"], ("未知", ""))
    if v == "未知":
        return "—", why or "未匹配"
    return v, why


def missing_table(em, title):
    ed = json.loads((ROOT / "palimyanmarpitaka/nissaya_editions.json").read_text(encoding="utf-8"))
    label = {e["file"]: e.get("label", "") for v in ed.values() for e in v}
    base_final = load_base_final()
    bio = {x["id"]: x for x in em if x["来源"] == "bio"}
    books = json.loads((ROOT / "work/wikipali/books.json").read_text(encoding="utf-8"))
    books.sort(key=lambda b: (b["book"], b["paragraph"]))
    rows = []
    for b in books:
        k = f"{b['book']}:{b['paragraph']}"
        if k not in MISSING_MAP:
            continue
        pmp, bios = MISSING_MAP[k]
        cells = []
        for f in pmp:
            if f in base_final:
                global FINAL
                FINAL = FINAL or load_final()
                v = FINAL.get(f, ("未知", ""))[0]
                cells.append(f"{f}（基础本，{v if v != '未知' else '版本未知'}）")
            else:
                cells.append(f"{f}（{label.get(f, '')}）")
        bcells = []
        for i in bios:
            v, c = bio_version(bio[i], base_final)
            bcells.append(f"{i}（{'版本未知' if v == '—' else v}，{c}）")
        rows.append([len(rows) + 1, k, b.get("toc") or b.get("title"), "<br>".join(cells) or "—", "<br>".join(bcells) or "—", NOTES.get(k, "")])
    return md(["序号", "book:para", "书名（WikiPali books）", "palimyanmarpitaka 文件（版本）", "bio（版本，置信度）", "备注"], rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = json.loads((ROOT / "palimyanmarpitaka/nissaya_downloads.json").read_text(encoding="utf-8"))
    title = {b["id"]: b["title"] for b in d["books"]}
    em = tsv("edition_map.tsv")
    base_final = load_base_final()
    q = {x["bio"]: x for x in tsv("bio_vs_pmp_quality.tsv")}
    bp = {x["bio"]: x for x in tsv("bio_vs_pmp.tsv") if x["名次"] == "1"}
    rows = []
    for x in em:
        if x["来源"] != "bio":
            continue
        base = x["对应pmp基础本"][4:] if x["对应pmp基础本"].startswith("pmp/") else ""
        work = title.get(base) or x["题名"]
        ver, conf = bio_version(x, base_final)
        tgt = bp.get(x["id"], {})
        if not base and tgt:
            near = f"最接近 {tgt['目标'].split('/')[-1][:30]}（{tgt['bio⊂目标']}）"
        else:
            near = ""
        qq = q.get(x["id"])
        diff = ""
        if qq:
            diff = f"{(int(qq['bio差异字数']) + int(qq['pmp差异字数'])) / (int(qq['bio字数']) + int(qq['pmp字数'])):.2%}"
        rows.append([x["id"], work, base or near, ver, x["得分"], conf, diff])
    (OUT / "bio.md").write_text(md(["bio", "典籍（缅）", "palimyanmarpitaka 基础本", "版本", "20字得分", "依据", "与基础本字差异率"], rows), encoding="utf-8")

    wm = tsv("wikipali_edition_map.tsv")
    rows = [[x["book"], x["para"], x["书名"], x["progress"], x["样本章节数"], x["最佳匹配"].split("/")[-1][:34], x["包含度"],
             wp_ver(x), x["置信度"]] for x in wm if x["channel名"] in ("နိဿယ", "nissaya", "နိဿယ-2", "similar nissaya-谢卿")]
    (OUT / "wikipali_nissaya.md").write_text(md(["book", "para", "书名", "完成度", "样本章节", "最佳匹配", "包含度", "推断版本", "置信度"], rows), encoding="utf-8")

    rows = [[x["channel名"], x["book"], x["书名"], x["progress"], wp_ver(x), x["置信度"], x["最佳匹配"].split("/")[-1][:34], x["包含度"]]
            for x in wm if x["channel名"] not in ("နိဿယ", "nissaya", "နိဿယ-2", "similar nissaya-谢卿")]
    (OUT / "wikipali_named.md").write_text(md(["channel名", "book", "书名", "完成度", "推断版本", "置信度", "最佳匹配", "包含度"], rows), encoding="utf-8")

    rows = [[x["book"], x["书名"], x["channel名"], x["progress"], x["版本"], x["版本置信度"], x["候选文本"]] for x in tsv("completion_candidates.tsv")]
    (OUT / "missing.md").write_text(missing_table(em, title), encoding="utf-8")
    (OUT / "inventory.md").write_text((ROOT / "work/report_tables/inventory.md").read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "completion.md").write_text(md(["book", "书名", "channel", "完成度", "版本", "置信度", "可用于补全的文本"], rows), encoding="utf-8")


if __name__ == "__main__":
    main()
