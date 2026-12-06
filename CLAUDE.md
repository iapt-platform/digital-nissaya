# CLAUDE.md

本仓库是 IAPT「数字 Nissaya 项目」的资料库：收集缅文 nissaya（巴利文献缅文逐词解释）的电子文本、扫描本元数据和书目，目标是把它们以 Unicode 与第六次结集巴利文本逐句对照、录入 WikiPali。项目背景见 `README.md`、`nissaya.md`、`项目计划书.md`。

## 目录与数据源

| 路径 | 内容 | 要点 |
|---|---|---|
| `bio/NsyData/*.txt` | 手工录入的 nissaya，**Zawgyi 编码**（字节是 UTF-8，但字形是 Zawgyi），未完成校对 | 125 个文件，编号 001–159 有缺号。**不要改动**，只作原始件 |
| `bio/NsyUni/*.txt` | 同上转成 Unicode 的版本，123 个（与 NsyData 一一对应，少两个 .sh） | 比对一律用这里 |
| `bio/NsyData/*.sh` | 编码检查/转换脚本（`iconv`，并非 Zawgyi→Unicode 转换器） | |
| `html-nissaya/` | 从 palimyanmarpitaka.blogspot.com 下载的 HTML 转成的 markdown | 律藏根本 5 本 + 义注 + 律复注（Vajirabuddhi、Vimativinodanī）+ 清净道论大复注 2 册；`ocr-toc.md` 是该站完整目录 |
| `nissaya-app/` | nissaya App 内 289 个扫描 PDF 的前两页截图（封面+版权页）与 `manifest.tsv` | `manifest.tsv` 给出 id、版本名（寺院/作者本）、所注典籍、总页数；详见 `nissaya-app/README.md` |
| `mula.md` `attha.md` `tika.md` `book_info.md` | 项目书目：按根本/义注/复注列出的 nissaya 书，含 pali-10101 式 ID、版本名、页数、WikiPali 链接/channel | |
| `msy-elibrary-*.txt` | Masoyin 电子图书馆书目（编号 + 转写书名 + 版本名） | |
| `paper-book.md` `leaved.md` | 已有纸质书 / 缺纸质书清单 | |
| `*.xlsx` `统计表.xlsx` `版本名词分类汇总.txt` | 早期统计表、版本名频次 | |

| `palimyanmarpitaka/` | palimyanmarpitaka 全量下载（2026-12-05）：`raw/<id>.html` 396 个原始文件 + `nissaya_downloads.json`（书目）+ `nissaya_editions.json`（版本标签、巴利页范围） | 来源 `https://sayadawtejinda.github.io/tipitaka/data/<id>.html`（博客页的下载按钮指向此处）。无版本后缀的 id 为基础本（标签 `မူလနိဿယ`），`_sheetNNN`/`_bhurakyi` 等为带版本名的本子 |

## 数据来源要点

- palimyanmarpitaka 的带版本本子里有两种页码：`[စာမျက်နှာ-N]` = 巴利原文页，`(နိဿယစာအုပ် စာမျက်နှာ N)` = nissaya 纸本页。
- bio 绝大多数文件 ≈ palimyanmarpitaka 基础本（同一底本，包含度 0.85–0.98），见 `reports/bio_vs_pmp.tsv`。
- WikiPali 一级章节完成度：`GET https://next.wikipali.cc/api/v3/tipitaka-chapter-channels/{book}/{para}?per_page=200`，(book, para) 取自 `wikipali books`；筛 `channel.type=nissaya`、`lang=my`。不要用子章节进度拼接。`wikipali versions` 不含进度。
- WikiPali 正文只抽样提取（`wikipali get --channel`），不要全量拉取。
- 版本比对结论见 `reports/版本比对报告.md`（由 `analysis/report_template.md` + `analysis/build_report_tables.py` 生成）。要点：palimyanmarpitaka 带版本本子的标签与 nissaya-app 截图一致（112/114），可当版本证据；判同一版本用 **20 字片段**包含度（同版本 0.4–0.7，异版本 ≤0.1），8 字片段会被共用的巴利原文干扰。
- 判定两个 nissaya 是否同一版本，证据优先级：段落释文对照（`analysis/passage_check.py`，≥0.70 同版本，0.55–0.70 相近，<0.55 不同）> 截图 > 20 字片段。最终结论在 `reports/text_edition_final.tsv`。归并版本名时忽略册次和“မူ”，ဘာဋီ = ဘာသာဋီကာ。
- WikiPali 部分 channel 名与文本不符（如增支根本 `sāsanāre` 实为 ဦးပညိဿရမူ），引用 channel 名前先查报告第 4.2 节。

## 文本格式差异（比对时必须先归一化）

- **巴利/缅文分隔符**：bio 用 `~`（`အရဟတော~ ပူဇော်...၊`），html-nissaya 用 `=`（`အရဟတော= ...။`），且 html 每个词条独占一行。
- **词条结束标点**：bio 多用 `၊`，html 多用 `။`。
- **页码标记**：bio 为 `(နှာ-၁)`；html 为 `[စာမျက်နှာ-၁](...#M1.0001)` 链接。页码是确定纸本版本的关键证据。
- bio 中有录入用的排版标记，如 `+ဝ၅ ... _ဝ၅`（标题）、`ဝဝ၁+`、`၁၈၆++`，比对前需剔除。
- html 有 blogger 的作者行、链接等噪声；文件中可能混有非本站内容（如 `parajika/[a-006]...pārājikabhāsāṭīkā(2).txt`、`tika/ဝဇိရဗုဒ္ဓိဋီကာနိဿယ*.txt/html`），使用前先确认来源。
- 缅文 Unicode 规范化：比较前做 NFC，并注意 Zawgyi 转换残留（如 `ဉ္စ` 被拆成 `ဉ ္စ`、`ပ ဉှာ` 之类空格）。

## 版本（edition）概念

同一部巴利典籍常有多个 nissaya「版本」，以寺院或作者命名：如 ဘုရားကြီးမူ (bhurākrī)、ပခုက္ကူမူ、မိုးထိမူ (miuthi)、ဘာသာဋီကာ (bhāṭī, 马哈甘达勇西亚多)、သာသနာရေးမူ 等。判断一个电子文本属于哪个版本，依据：书首/书尾题记、页码范围与 `nissaya-app/manifest.tsv` 的「总页数」、封面截图上的书名与出版信息、msy-elibrary 书目。

## 工作约定

- 原始资料（`bio/`、`html-nissaya/`、`nissaya-app/`、`palimyanmarpitaka/`）只读；脚本放 `analysis/`，中间结果放 `work/`（OCR、API 缓存），产出清单和报告放 `reports/`。
- 判断版本时把 WikiPali 完成度也作为指标：WikiPali 某书完成度过低可能是录入不全，若 bio / palimyanmarpitaka 有同版本的 nissaya，可考虑用来补全。
- Python 处理缅文时始终 `encoding="utf-8"`，并做 `unicodedata.normalize("NFC", …)`。
- 查询 WikiPali 现有资源用本机 `wikipali` CLI（`books`、`versions`、`toc`、`channels` 等子命令），只读，不写入。
- 报告用中文；书名同时给缅文与巴利转写。
