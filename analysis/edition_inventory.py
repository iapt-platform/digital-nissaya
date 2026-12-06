"""逐个 WikiPali 一级章节，列出 bio / palimyanmarpitaka 中有、而 WikiPali 未收录的 nissaya 版本。

对应关系：
  WORK_MAP   palimyanmarpitaka 典籍（edition_of 或基础本 id）→ WikiPali 一级章节（books 的 book:paragraph），人工核定
  BIO_EXTRA  不属于 palimyanmarpitaka 基础本、也未与其版本本子判为同一版本的 bio 文件 → 一级章节，人工核定
版本名（证据优先级：段落释文对照 > 截图 > 20 字片段包含度）：
  palimyanmarpitaka 带标签本子 → 其标签；
  基础本 / 不属于基础本的 bio → reports/passage_check.tsv 释文相似度 ≥ 0.70 取该本子标签，0.55–0.70 记“X?”（相近），
      否则 reports/base_edition_final.tsv（截图 + 全文）或 edition_map 的推断；仍无法命名的记“版本未知：<文件>”；
  bio 属于某基础本时与基础本同组。
  版本按名称主体归并：忽略册次 (ပ)(ဒု)…、‘မူ’；ဘာဋီ 视同 ဘာသာဋီကာ（马哈甘达勇本的简称）。
WikiPali 现有：完成度 ≥ MIN_PROGRESS 的缅文 nissaya channel。
WikiPali 已收录某版本 ⇔ 该章节某 channel 的样本与该版本任一文件 8-gram 包含度 ≥ COVER
     （work/wikipali_vs_corpus_all.tsv 及补抽样本 work/wikipali/extra_samples.json），
     或该 channel 的推断版本与之同名（推断置信度为确定/很可能，或最佳匹配为带标签本子且包含度 ≥ 0.55；
     “X?”即相近者不算）；channel 名为 Bhāsāṭīkā / miuthi 时，若样本与该版本文件包含度 ≥ 0.45，取 channel 名为版本。
     最高包含度在 0.55–0.70 的标注“与 WikiPali 现有文本相近”。
输出：reports/edition_inventory.tsv（每章节 × 每版本一行）、reports/text_edition_final.tsv（每个基础本 / bio 文件的最终版本结论）、
     work/report_tables/inventory.md
用法：python3 -I analysis/edition_inventory.py
"""
import collections
import csv
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
COVER = 0.7
NEAR = 0.55
MIN_PROGRESS = 0.02
PASS_SAME, PASS_NEAR = 0.70, 0.55

E = lambda *ks: list(ks)  # noqa: E731
WORK_MAP = {
    "mula_vi_01": E("213:3"), "mula_vi_02": E("214:3", "214:2162"), "mula_vi_03": E("215:3"),
    "mula_vi_04": E("216:3"), "mula_vi_05": E("217:3"),
    "mula_di_01": E("93:3"), "mula_di_02": E("94:3"), "mula_di_03": E("95:3"),
    "mula_ma_01": E("164:3"), "mula_ma_02": E("165:3"), "mula_ma_03": E("166:3"),
    "mula_sa_01": E("167:3"), "mula_sa_02": E("168:3"), "mula_sa_03": E("169:3"), "mula_sa_04": E("170:3"),
    "mula_sa_05": E("171:3"),
    "mula_an_01": E("84:3"), "mula_an_02": E("85:3"), "mula_an_03": E("86:3"), "mula_an_04": E("87:3"),
    "mula_an_05": E("88:3"), "mula_an_06": E("89:3"), "mula_an_07": E("90:3"), "mula_an_08": E("91:3"),
    "mula_an_09": E("92:3"), "mula_an_10": E("82:3"), "mula_an_11": E("83:3"),
    "mula_ku_01": E("154:3"), "mula_ku_02": E("156:3"), "mula_ku_03": E("157:3"), "mula_ku_04": E("158:3"),
    "mula_ku_05": E("159:3"), "mula_ku_06": E("160:3"), "mula_ku_07": E("161:3"), "mula_ku_08": E("162:3"),
    "mula_ku_09": E("163:3"), "mula_ku_10": E("143:3"), "mula_ku_11": E("144:3", "144:6534"),
    "mula_ku_12": E("145:3"), "mula_ku_13": E("146:3"), "mula_ku_14": E("148:3"), "mula_ku_15": E("147:3"),
    "mula_ku_16": E("149:3"), "mula_ku_17": E("150:3"), "mula_ku_18": E("151:3"), "mula_ku_19": E("152:3"),
    "mula_ku_20": E("153:3"), "mula_ku_21": E("155:3"),
    "mula_bi_01": E("73:3"), "mula_bi_02": E("74:3"), "mula_bi_03": E("75:3"), "mula_bi_04": E("76:3"),
    "mula_bi_05": E("77:3"), "mula_bi_06_01": E("78:3"), "mula_bi_06_02": E("79:3"), "mula_bi_06_03": E("80:3"),
    "mula_bi_07_01": E("81:3"), "mula_bi_07_02": E("69:3"), "mula_bi_07_03": E("70:3"), "mula_bi_07_04": E("71:3"),
    "mula_bi_07_05": E("72:3"),
    "attha_vi_01_01": E("138:3"), "attha_vi_01_02": E("138:3"), "attha_vi_02": E("139:3", "139:925"),
    "attha_vi_03": E("140:3"), "attha_vi_04": E("141:3"), "attha_vi_05": E("142:3"),
    "attha_di_01": E("103:3"), "attha_di_02": E("104:3"), "attha_di_03": E("105:3"),
    "attha_ma_01_01": E("130:3"), "attha_ma_01_02": E("130:3"), "attha_ma_02": E("131:3"), "attha_ma_03": E("132:3"),
    "attha_sa_01": E("133:3"), "attha_sa_02": E("134:3"), "attha_sa_03": E("135:3"), "attha_sa_04": E("136:3"),
    "attha_sa_05": E("137:3"),
    "attha_an_01": E("99:3"), "attha_an_02": E("100:3", "100:325", "100:997"),
    "attha_an_03": E("101:3", "101:503", "101:792"), "attha_an_04": E("102:3", "102:275", "102:409", "102:706"),
    "attha_ku_01": E("116:3"), "attha_ku_02_01": E("122:3"), "attha_ku_02_02": E("122:3"), "attha_ku_03": E("123:3"),
    "attha_ku_04": E("124:3"), "attha_ku_05_01": E("125:3"), "attha_ku_05_02": E("125:3"), "attha_ku_06": E("126:3"),
    "attha_ku_07": E("127:3"), "attha_ku_08_01": E("128:3"), "attha_ku_08_02": E("129:3"), "attha_ku_09": E("106:3"),
    "attha_ku_10": E("107:3"), "attha_ku_11": E("107:3"), "attha_ku_12": E("108:3"), "attha_ku_13": E("109:3"),
    "attha_ku_18_01": E("120:3"), "attha_ku_18_02": E("120:3"), "attha_ku_20": E("121:3"),
    "attha_ku_zat_01": E("110:4"), "attha_ku_zat_02": E("111:3"), "attha_ku_zat_04": E("113:4"),
    "attha_ku_zat_05": E("113:5312", "114:1"), "attha_ku_zat_06": E("115:3"), "attha_ku_zat_07": E("117:3"),
    "attha_bi_01": E("96:4"), "attha_bi_02": E("97:4"),
    "attha_bi_03": E("98:4", "98:173", "98:474", "98:1623", "98:1880"),
    "tika_vi_01": E("204:3"), "tika_vi_02": E("205:3"), "tika_vi_03": E("206:3", "206:717", "206:1753", "206:2154"),
    "tika_vi_04": E("209:3", "209:166", "209:992", "209:1708", "209:2217", "209:2428"),
    "tika_vi_05": E("210:3"), "tika_vi_06": E("210:1658", "210:1779", "210:2431", "210:2792"),
    "tika_di_01_02": E("188:3"), "tika_di_01_03": E("189:3"), "tika_di_02": E("186:3"), "tika_di_03": E("187:3"),
    "tika_bi_01": E("172:3"), "tika_bi_02_01": E("173:3"),
    "tika_bi_03": E("174:4", "174:100", "174:201", "174:865", "174:1059"),
    "annya_vi_01_01": E("207:3", "207:524"), "annya_vi_01_02": E("207:1215"), "annya_vi_01_03": E("212:2"),
    "annya_vi_01_04": E("212:671"), "annya_vi_02": E("208:3"), "annya_vi_05_01": E("203:3"),
    "annya_bi_01": E("64:2"), "annya_bi_02": E("65:2"), "annya_bi_03": E("66:2"), "annya_bi_04": E("67:2"),
    "annya_bi_05": E("178:2"), "annya_bi_06": E("178:875"),
    "annya_sadda_01": E("14:2"), "annya_sadda_02": E("17:2"), "annya_sadda_03": E("13:2"), "annya_sadda_07": E("15:2"),
    "annya_sadda_08": E("16:2"), "annya_sadda_14": E("10:2"),
    # annya_sadda_09 Saddanīti suttamālā、annya_sadda_16 Kaccāyanasāra、annya_sadda_17 Saddatthabhedacintā：WikiPali books 中无对应
}
BIO_EXTRA = {
    "012": E("204:3"), "013": E("205:3"), "014": E("206:3"), "015": E("207:1215"), "016": E("208:3"),
    "113": E("128:3"), "114": E("129:3"), "118": E("108:3"), "120": E("110:4"), "121": E("111:3"), "122": E("112:4"),
    "127": E("118:3"), "128": E("119:3"), "136": E("75:3"), "139": E("78:3"), "140": E("79:3"), "142": E("81:3"),
    "144": E("72:3"),
}
NOT_IN_WIKIPALI = {"annya_sadda_09": "Saddanīti (suttamālā)", "annya_sadda_16": "Kaccāyanasāra",
                   "annya_sadda_17": "Saddatthabhedacintā"}


def tsv(p):
    return list(csv.DictReader(open(ROOT / p, encoding="utf-8"), delimiter="\t"))


def key(s):
    """版本名主体：去册次、空白、‘မူ’、‘?’；ဘာဋီ = ဘာသာဋီကာ"""
    k = re.sub(r"\(.*?\)|\s|မူ|\?", "", s or "")
    return "ဘာသာဋီကာ" if k == "ဘာဋီ" else k


def gkey(v):
    """分组键：‘X?’（相近）与 X 分开"""
    return key(v) + ("?" if v.endswith("?") else "")


# channel 名本身就是版本名、且经文本核实名实相符的（sāsanāre 已证实不符，不列入）
CHANNEL_NAME_LABEL = {"Bhāsāṭīkā-ဘာသာဋီကာ": "ဘာသာဋီကာ", "miuthi-မိုးထိ": "မိုးထိ"}
NAME_CORROBORATE = 0.45


def shingles(t, n=8):
    import sys as _s
    _s.path.insert(0, str(ROOT / "analysis"))
    from match_screenshots import norm_chars
    t = norm_chars(t)
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def main():
    d = json.loads((ROOT / "palimyanmarpitaka/nissaya_downloads.json").read_text(encoding="utf-8"))
    ed = json.loads((ROOT / "palimyanmarpitaka/nissaya_editions.json").read_text(encoding="utf-8"))
    label = {e["file"]: e.get("label", "") for v in ed.values() for e in v}
    books = {b["id"]: b for b in d["books"]}
    wbooks = {f"{b['book']}:{b['paragraph']}": b for b in json.loads((ROOT / "work/wikipali/books.json").read_text(encoding="utf-8"))}
    bf = {x["基础本"]: x for x in tsv("reports/base_edition_final.tsv")}
    em = {x["id"]: x for x in tsv("reports/edition_map.tsv") if x["来源"] == "bio"}

    # 段落释文对照：每个文本取相似度最高的本子
    pc = {}
    for x in tsv("reports/passage_check.tsv"):
        if x["释文相似度中位数"] in ("None", ""):
            continue
        sc = float(x["释文相似度中位数"])
        if sc > pc.get(x["文本"], (0, ""))[0]:
            pc[x["文本"]] = (sc, x["版本标签"])

    def decide(tid, fallback):
        """tid: 基础本 id 或 'bio:NNN'。返回 (版本名, 依据)"""
        if tid in pc:
            sc, lab = pc[tid]
            if sc >= PASS_SAME:
                return lab, f"释文对照 {sc}"
            if sc >= PASS_NEAR:
                return lab + "?", f"释文对照 {sc}（相近）"
            if fallback[0] and not fallback[0].endswith("?") and "截图" in fallback[1]:
                return fallback
            return "", f"释文对照 {sc}（不同）"
        return fallback

    def base_version(fid):
        x = bf.get(fid, {})
        v, why = x.get("综合版本", "未知"), x.get("依据", "")
        if v == "未知":
            v = ""
        if not v and label.get(fid) not in (None, "", "မူလနိဿယ"):
            v, why = label[fid], "palimyanmarpitaka 自带标签"
        return decide(fid, (v, why))

    # 1. 每个章节的候选文本 → (版本名, 依据)；版本名为空时按文本单列“版本未知”
    cand = collections.defaultdict(dict)
    basever = {}
    for fid, b in books.items():
        w = b.get("edition_of", fid)
        if "edition_of" in b:
            v, why = label.get(fid, ""), "palimyanmarpitaka 标签"
        else:
            v, why = base_version(fid)
            basever[fid] = (v, why)
        for ent in WORK_MAP.get(w, []):
            cand[ent][f"palimyanmarpitaka/raw/{fid}.html"] = (v or f"版本未知（{fid}）", why)
    for bid, x in em.items():
        base = x["对应pmp基础本"][4:] if x["对应pmp基础本"].startswith("pmp/") else ""
        if base:
            v, bwhy = basever.get(base, ("", ""))
            v = v or f"版本未知（{base}）"
            why = f"同基础本 {base}" + (f"：{bwhy}" if bwhy else "")
            ents = WORK_MAP.get(base, [])
        else:
            if x["置信度"] in ("同一版本", "很可能同一版本"):
                fb = (x["推断版本"], "20字片段 " + x["得分"])
            elif x["置信度"] == "相近版本(存疑)":
                fb = (x["推断版本"] + "?", "20字片段 " + x["得分"] + "（相近）")
            else:
                fb = ("", "未匹配")
            v, why = decide("bio:" + bid, fb)
            v = v or f"版本未知（bio {bid}）"
            src = x["依据文件"]
            ents = BIO_EXTRA.get(bid) or WORK_MAP.get(books.get(src, {}).get("edition_of", src), [])
        for ent in ents:
            cand[ent][f"bio/NsyUni/{bid}.txt"] = (v, why)

    # 每个文本的最终版本结论（供报告第 6.2、7 节使用）
    with open(ROOT / "reports/text_edition_final.tsv", "w", encoding="utf-8") as f:
        f.write("文本\t版本\t依据\n")
        for fid, (v, why) in sorted(basever.items()):
            f.write(f"{fid}\t{v or '未知'}\t{why}\n")
        seen = set()
        for ent, files in cand.items():
            for fpath, (v, why) in files.items():
                if fpath.startswith("bio/") and fpath not in seen:
                    seen.add(fpath)
                    f.write(f"bio:{fpath.split('/')[-1][:-4]}\t{'未知' if v.startswith('版本未知') else v}\t{why}\n")

    # 2. WikiPali 现有 channel、样本得分、推断版本
    prog = {}
    for x in tsv("reports/wikipali_nissaya_progress.tsv"):
        if x["channel"] and float(x["progress"] or 0) >= MIN_PROGRESS:
            prog[(x["channel"], f"{x['book']}:{x['para']}")] = (x["channel名"], float(x["progress"] or 0))
    score = collections.defaultdict(float)
    for x in tsv("work/wikipali_vs_corpus_all.tsv"):
        k = (x["channel"], f"{x['book']}:{x['para']}")
        if k in prog:
            score[(k[1], x["文件"])] = max(score[(k[1], x["文件"])], float(x["包含度"]))
    chan_label = {}
    for x in tsv("reports/wikipali_edition_map.tsv"):
        k = (x["channel"], f"{x['book']}:{x['para']}")
        best_is_label = x["最佳匹配"].startswith("palimyanmarpitaka/") and float(x["包含度"] or 0) >= NEAR
        if x["推断版本"] and (x["置信度"] in ("确定", "很可能") or best_is_label):
            chan_label[k] = x["推断版本"]
    extra_p = ROOT / "work/wikipali/extra_samples.json"
    extra = json.loads(extra_p.read_text(encoding="utf-8")) if extra_p.exists() else {}
    for k, t in extra.items():
        ch, ent = k.split("|")
        if (ch, ent) not in prog or len(t) < 500:
            continue
        sh = shingles(t)
        best = (0, "")
        for f in cand.get(ent, {}):
            fs = shingles((ROOT / f).read_text(encoding="utf-8") if f.endswith(".txt") else
                          re.sub(r"<[^>]+>", " ", (ROOT / f).read_text(encoding="utf-8")))
            sc = len(sh & fs) / max(len(sh), 1)
            score[(ent, f)] = max(score[(ent, f)], sc)
            if sc > best[0]:
                best = (sc, f)
        if best[0] >= NEAR:
            chan_label[(ch, ent)] = cand[ent][best[1]][0]

    for (c, ent), (n, _) in prog.items():
        lab = CHANNEL_NAME_LABEL.get(n)
        if not lab or (c, ent) in chan_label and not chan_label[(c, ent)].endswith("?"):
            continue
        sc = max([score.get((ent, f), 0) for f, (v, _) in cand.get(ent, {}).items() if key(v) == key(lab)] or [0])
        if sc >= NAME_CORROBORATE:
            chan_label[(c, ent)] = lab + "（据 channel 名）"

    rows, table = [], []
    for ent in sorted(cand, key=lambda e: tuple(map(int, e.split(":")))):
        chs = [(c, n, p) for (c, e), (n, p) in prog.items() if e == ent]
        if not chs:
            continue  # WikiPali 无缅文 nissaya 的章节见 6.2
        have = {key(chan_label[(c, ent)].replace("（据 channel 名）", "")) for c, _, _ in chs
                if (c, ent) in chan_label and not chan_label[(c, ent)].endswith("?")}
        wp_desc = "<br>".join(f"{n}（{p:.2f}）→ {chan_label.get((c, ent), '版本未定')}" for c, n, p in sorted(chs, key=lambda z: -z[2]))
        groups = collections.defaultdict(list)
        for f, (v, why) in cand[ent].items():
            groups[gkey(v) if not v.startswith("版本未知") else v].append((f, v, why))
        missing = []
        for g, items in sorted(groups.items()):
            best = max(score.get((ent, f), 0) for f, _, _ in items)
            covered = best >= COVER or (not g.startswith("版本未知") and not g.endswith("?") and g in have)
            names = sorted({v for _, v, _ in items})
            for f, v, why in items:
                rows.append([ent, wbooks.get(ent, {}).get("toc", ""), g, "是" if covered else "否", round(best, 3),
                             f.split("/")[-1], v, why, wp_desc.replace("<br>", "; ")])
            if not covered:
                fl = "、".join(("bio " + f.split("/")[-1][:-4]) if f.startswith("bio/") else f.split("/")[-1][:-5]
                              for f, _, _ in sorted(items))
                title = g if g.startswith("版本未知") else " / ".join(names)
                if g.endswith("?"):
                    title += "（与该版本相近，未确认）"
                near = "（与 WikiPali 现有文本相近）" if best >= NEAR else ""
                missing.append(f"**{title}**{near}：{fl}")
        if missing:
            table.append([len(table) + 1, ent, wbooks.get(ent, {}).get("toc", ""), wp_desc, "<br>".join(missing)])
    with open(ROOT / "reports/edition_inventory.tsv", "w", encoding="utf-8") as f:
        f.write("book:para\t书名\t版本组\tWikiPali已收录\t样本最高包含度\t文件\t版本名\t版本依据\tWikiPali现有channel（完成度）→版本\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    head = ["序号", "book:para", "书名（WikiPali books）", "WikiPali 现有 channel（完成度）→ 版本", "WikiPali 未收录的版本：文件"]
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("-" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in table]
    (ROOT / "work/report_tables").mkdir(parents=True, exist_ok=True)
    (ROOT / "work/report_tables/inventory.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    n_ver = sum(r.count("**") // 2 for r in (row[4] for row in table))
    print(f"有 WikiPali 缅文 nissaya 的章节 {len({r[0] for r in rows})}，其中有未收录版本的 {len(table)} 章节、{n_ver} 个版本条目")


if __name__ == "__main__":
    main()
