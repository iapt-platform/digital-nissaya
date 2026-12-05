# bio / palimyanmarpitaka / WikiPali 缅文 Nissaya 版本比对报告

生成日期：2026-12-05　·　数据与脚本见文末「复现」一节

## 1. 结论摘要

1. **bio 与 palimyanmarpitaka 基础本是同一份文本的两个分支。** bio 的 123 个文件中，77 个与 palimyanmarpitaka 的“基础本”（标签为 `မူလနိဿယ`、无版本名的那 99 个文件）双向包含度都在 0.8 以上。逐字比对 83 对文件（约 8100 万字），差异率中位数 1.3%，绝大多数是 1–2 个字的差别。两边页码标记相同，都用巴利原文页；连一些错误也一样，例如双论第三册中误混入了一段藏释（Peṭakopadesa）。
2. **两者质量各有长短，palimyanmarpitaka 略好。** bio 的问题集中在 Zawgyi→Unicode 转换残留和漏字。palimyanmarpitaka 做过拼写规范化（ါ→ာ），并补上了不少漏字；但 palimyanmarpitaka 也有自己的漏段，bio 也有 palimyanmarpitaka 没有的段落。详见第 5 节。
3. **palimyanmarpitaka 另有 297 个带版本名的本子，标签可信。**palimyanmarpitaka 的“版本本子”（`_sheetNNN`、`_bhurakyi` 等）与 nissaya-app PDF 截图（正文前两页）逐张对照，版本名一致的有 112/114。所以这些标签可以直接当作版本证据用。
4. **bio 的版本归属**（以 20 字片段与带版本本子比对）：
   - 同一版本 54 个，很可能同一版本 23 个；
   - 相近但不是同一个本子 21 个：主要是律藏根本五本（001–005）、长部根本（028–030）、增支部根本部分分册、几部律藏复注（012、013、015、016）；
   - palimyanmarpitaka 没有对应版本、无法判定 25 个：中部根本（039–041）、相应部根本（050–053）、长部巴提卡品义注（033）、部分小部义注和本生义注、论藏根本若干册（136、138–140、142、144）等。
   - 结合 nissaya-app 截图（第 5.5 节），又确认了 6 个基础本及其对应的 bio 文件：律藏波逸提、大品、小品根本，长部大品根本，分别论、论事根本。第 7 节总表已采用综合结论。
5. **WikiPali 上名为 `နိဿယ`（当时不知道版本）的 channel，共 39 个“书 × channel”组合。** 其中能确定版本的 19 个，很可能的 11 个，无法判定的 9 个。主体是小部根本（မိုးထိမူ）、相应/中部根本（သာသနာရေးမူ）、长部新复注（ညောင်ရမ်းမူ），以及几部律藏复注。详见第 4.1 节。
6. **WikiPali 有几个 channel 的名字和实际文本不符**，例如：
   - 增支部根本的 `sāsanāre` channel，实际是 ဦးပညိဿရမူ；
   - Vajirabuddhi 复注的 `arhaငaindāsabha` channel，实际是 ဆင်တဲမူ；
   - 中部根本第一册的 `Sujanābhivaṃsa` channel，实际是 သာသနာရေးမူ；
   - 律藏大品的 `နိဿယ-2` channel，实际是 ဘာသာဋီကာ。

   详见第 4.2 节。
7. **WikiPali 完成度偏低、但另外两个来源有同版本文本的，共 63 条**，可以考虑拿来补全，见第 6 节。最直接的一例：WikiPali 的 `bhurākrī` 波罗夷（完成度 0.51）与 bio 001 / palimyanmarpitaka 基础本 `mula_vi_01` 是同一文本（样本包含度 0.998），可以直接补齐。

## 2. 数据

| 来源 | 内容 | 版本信息 |
|---|---|---|
| bio | `bio/NsyUni` 123 个 Unicode 文件（由 `NsyData` 的 Zawgyi 文本转换），覆盖三藏根本、义注、复注 | 无 |
| palimyanmarpitaka 基础本 | 99 个文件，标签 `မူလနိဿယ` | 无 |
| palimyanmarpitaka 版本本子 | 297 个文件，带版本名（如 ဘုရားကြီးမူ、မိုးထိမူ (ပ)），含 nissaya 纸本页码 | 有 |
| nissaya-app | 289 个 PDF 的正文前两页截图 + `manifest.tsv` 版本名 | 有（manifest） |
| WikiPali | 281 个一级章节中，164 个有缅文 nissaya channel（共 228 条）；完成度取自 `v3/tipitaka-chapter-channels` | channel 名（部分为 `နိဿယ`） |

palimyanmarpitaka 的下载页是 `https://sayadawtejinda.github.io/tipitaka/nissaya_downloads.html`（博客页的下载按钮指向这里），2026-12-05 全量下载了 396 个文件，共 1.3 GB。

## 3. 方法与证据链

所有比较都在“归一化文本”上做：只保留缅文字母，去掉标点、分隔符（`~`、`=`、`၊`、`။`）、空白和页码标记，并抹平几种常见的 OCR / 编码混淆（ါ/ာ、数字 ၀/字母 ဝ、ေ 的位置等）。

1. **截图 → palimyanmarpitaka 版本本子**（验证标签）。对截图 OCR（tesseract-mya），取 6 字片段，只在约两页的局部窗口内计分。112/114 张截图命中 palimyanmarpitaka 同名版本的文件，命中位置是 nissaya 纸本第 1–2 页。
2. **无版本文本 → palimyanmarpitaka 版本本子**（推断版本）。比较 bio 文件、palimyanmarpitaka 基础本与全部带标签本子的 **20 字片段**包含度（双向取大）。20 字的连续串必然跨入缅文释文，所以即使两本共用巴利原文也很难偶然重合。阈值用已知案例校准：

   | 情况 | 得分 |
   |---|---|
   | 已知同一版本 | 0.5–0.7 |
   | 已知不同版本 | ≤ 0.1 |

   判定规则：

   | 判定 | 条件 |
   |---|---|
   | 同一版本 | 得分 ≥ 0.4，且比次高的其他版本高 0.15 以上 |
   | 很可能同一版本 | 得分 ≥ 0.3，且比次高的其他版本高 0.1 以上 |
   | 相近版本（存疑） | 0.15 ≤ 得分 < 0.3 |
   | 未匹配 | 得分 < 0.15 |

   “相近版本”的含义已用实例验证。以波罗夷为例，bio 001 释 `ဝေရဉ္ဇာယံ` 为 `ဝေရဉ္ဇာပြည်၌`，ဘုရားကြီးမူ 释为 `ဝေရဉ္ဇအမည်ရှိသော ပြည်၌`：措辞相近，但不是同一个本子。
3. **WikiPali channel → 来源文本**（推断 channel 的版本）。每个 channel 在每个一级章节下，取所有子章节的开头摘要（约 300 字/章）为样本，与全部来源算 8 字片段包含度：同一文本 ≥ 0.85，不同版本 0.4–0.6。
   - 最佳匹配是带标签本子：直接取该标签。
   - 最佳匹配是 bio 或 palimyanmarpitaka 基础本：沿用第 2 步对它的推断；如果那一步是“相近”或“未匹配”，结果标为不确定，版本名后加 `?`。
4. **bio ↔ palimyanmarpitaka 基础本的质量比较**：每个字符一行，用 GNU `diff` 求全文差异块，再按块的大小和类型分类。

## 4. WikiPali channel 的版本识别

### 4.1 名为 `နိဿယ` / `nissaya` 的 channel（原先不知道版本）

{{TABLE_WIKIPALI_NISSAYA}}

说明：

- **小部根本系列（143–162）：** 样本与 bio / palimyanmarpitaka 基础本几乎一致（0.83–0.94），而基础本与 palimyanmarpitaka `မိုးထိမူ` 本子是同一版本。因此这批应为 **မိုးထိမူ（Moe Hti 本）**。msy-elibrary 书目里小部根本也都标为 miuthi，可以互相印证。
- **151、158、165、167：** 直接命中 palimyanmarpitaka 带标签本子，分别是 သာသနာရေးမူ、သဇ္ဇနောဒယ、သာသနာရေးမူ、သာသနာရေးမူ。
- **188/189 长部 Sīlakkhandhavagga 新复注：** 等于 bio 037/038，即 **ညောင်ရမ်းမူ**。
- **205 Sāratthadīpanī（波罗夷复注）：** 等于 palimyanmarpitaka `tika_vi_02_sheet529`，即 **ရှေးမူ**。
- **212 Kaṅkhāvitaraṇī 古复注：** 是 **အရှင်ပညာဓိက-ကင်္ခါဋီဟော**。同书新复注是 **ပခုက္ကူမူ (ဒု)**。
- **无法判定：**
  - 9、23、178、179、211（Abhidhānappadīpikāṭīkā、Paramatthadīpanī、Abhidhammatthavibhāvinī、Abhidhammāvatāra 复注、Vinayālaṅkāra）：三个来源里都没有对应文本，最高包含度不到 0.55。
  - 204、206：只能对上 bio 012/014，而 bio 这两个文件本身版本存疑或未匹配。
  - 115、186：样本太少，或匹配分散。
- **两个疑似挂错书的 channel：** 116 Khuddakapāṭha-aṭṭhakathā 下的 `similar nissaya-谢卿`，内容其实是经集义注；118 Mahāniddesa-aṭṭhakathā 下的 `nissaya`，内容其实是大义释根本。两者都只有 1 个章节，建议核查。

### 4.2 有名字的 channel：名称与文本是否一致

{{TABLE_WIKIPALI_NAMED}}

和 channel 名不一致、值得注意的有：

| WikiPali channel | 范围 | 文本实际版本 | 说明 |
|---|---|---|---|
| `sāsanāre-သာသနာရေး` | 增支部根本 82–92 | **ဦးပညိဿရမူ** | 截图 50001–50005（ဦးပညိဿရ）命中同一批 palimyanmarpitaka 文件。可能是把出版者（宗教部）和作者混用了 |
| `arhaငaindāsabha` | Vajirabuddhi 复注 209 | **ဆင်တဲမူ** | 同一 channel 名用在 Vimativinodanī（210）上是对的 |
| `Sujanābhivaṃsa` | 中部根本第一册 164 | **သာသနာရေးမူ** | |
| `နိဿယ-2` | 律藏大品根本 215 | **ဘာသာဋီကာ** | |
| `bhurākrī` | 波罗夷根本 213 | 与 bio 001 / palimyanmarpitaka 基础本相同，但与 palimyanmarpitaka 的 ဘုရားကြီးမူ 本只是“相近” | 是否真是 ဘုရားကြီးမူ 存疑；msy-elibrary 另列有波罗夷的 miuthi 本，也是候选 |

## 5. bio 与 palimyanmarpitaka：质量差异与关系

### 5.1 统计（83 对文件，共约 8100 万字）

| 指标 | bio 一侧 | palimyanmarpitaka 一侧 |
|---|---|---|
| 差异字数占比 | 0.97% | 2.13% |
| 1–2 字差异块 | 537,068 | （同左，块是双方共有） |
| 3–10 字 / 11–200 字 / >200 字 | 90,850 / 35,390 / 537 | |
| 仅一方有的 >200 字大段 | 9.0 万字 | 22.7 万字 |

逐书差异率见第 7 节 bio 总表的最后一列。

### 5.2 差异类型与错在哪一方

| 类型 | 例子（bio → palimyanmarpitaka） | 判断 |
|---|---|---|
| Zawgyi 转换残留：ေ 位置错 | `အေဿာသိ` → `အဿောသိ` | bio 错 |
| Zawgyi 转换残留：叠字顺序 | `ဝဎ္ဍ` → `ဝဍ္ဎ`（vaḍḍha） | bio 错 |
| Zawgyi 转换残留：字母组合 | `စျာန်` → `ဈာန်` | bio 错（Zawgyi 用 စ+ျ 表示 ဈ） |
| 乱码 | `ဂန႖ာ` → `ဂန္တွာ` | bio 错（转换后残留的 U+1096） |
| 拼写规范化 | `ငှါ`、`စီးပွါး` → `ငှာ`、`စီးပွား` | palimyanmarpitaka 按现代正字法统一，旧写法不算错 |
| 漏字 | palimyanmarpitaka 多出 `ဒီပန္တရေ`、`ကိုယ်တော်၏`、`ဧတံ`、`သို့` 等 | 多为 bio 漏录，palimyanmarpitaka 补上 |
| 大段缺失 | bio 缺：法集论根本约 4 万字、增支三集约 1.4 万字、发趣/双论若干段；palimyanmarpitaka 缺：009、031、038、099 等文件里若干段 | 双方都有漏段 |
| 排版标记 | bio 有 `+ဝ၅…_ဝ၅`、`ဝဝ၁+`、`186++` 等录入标记 | bio 未清理 |

### 5.3 关系推测

- **同源。** 包含度在 0.85 以上，99% 的字相同，页码体系相同，分段、标题措辞相同，连错误也相同：bio 141 和 palimyanmarpitaka `mula_bi_06_03` 在同一位置都误混入了一段藏释 nissaya。
- **不是简单的互相拷贝。** 双方都有对方没有的大段文字，所以谁都不是另一方的超集。
- **bio 保留的是较早的 Zawgyi 形态。** `NsyData` 是 Zawgyi 原件，`NsyUni` 是机器转换，转换残留明显。palimyanmarpitaka 是 Unicode 版，经过拼写规范化和补字。

**推测：** 两者来自同一套 Zawgyi 录入稿，很可能就是 palimyanmarpitaka 早期（博客 2010 年起）的录入成果。bio 是这套稿子较早的一个拷贝；palimyanmarpitaka 之后转成 Unicode，继续校对、补字，也在整理中丢失了少数段落。拿 palimyanmarpitaka 2021 年旧版（`html-nissaya`）和 2026 年新版分别跟 bio 比，差异率相近（0.5–1%），而旧版已经有 ါ→ာ 的规范化，所以无法判断 palimyanmarpitaka 的修订具体发生在哪一年。

**实际建议：**
- 两者可以互校：bio 有而 palimyanmarpitaka 缺的段落，可以补进 palimyanmarpitaka；反之亦然。
- 以 palimyanmarpitaka 文本为底本、用 bio 补段落，比反过来做省力，因为 bio 的转换残留需要先系统修正。
- bio 中另有 46 个文件不属于 palimyanmarpitaka 基础本：
  - 28 个与 palimyanmarpitaka 某个版本本子是同一版本（或很可能是），只是录入不同，可以互校；
  - 4 个相近（012、013、015、016）；
  - 14 个 palimyanmarpitaka 没有对应版本：014、113、114、118、120–122、127、128、136、139、140、142、144。见第 7 节。

### 5.4 palimyanmarpitaka 版本本子与 WikiPali 的关系（附带发现）

WikiPali 上不少 channel 的样本与 palimyanmarpitaka 版本本子高度相似：8 字片段包含度 0.9–0.97，120 字窗口逐字吻合 20–85%。例如增支部根本 ↔ `mula_an_*_sheet031–035`，相应部根本 ↔ `mula_sa_*_sheet026–030`。它们是同一版本、文本高度一致，但不是同一文件的拷贝。双方是否共用了同一份录入稿，目前证据不足，暂不下结论。

### 5.5 用 nissaya-app 截图直接判定 palimyanmarpitaka 基础本的版本

做法是：每张截图先按它命中的带标签本子，归到所属典籍；然后比较同一典籍的截图在基础本上的得分和在自家 sheet 本上的得分，求比值，称为“相对得分”。OCR 太差（在自家 sheet 上得分不到 0.15）的截图不用。相对得分 ≥ 0.6 判为同一版本。相对得分低不一定说明版本不同，因为基础本可能不含该册开头的序文、礼敬偈；例如 `attha_vi_04`，全文比对显示同一版本（0.69），截图只有 0.25。

逐张明细见 `reports/base_vs_app_screenshots.tsv`，与全文比对合并后的结论见 `reports/base_edition_final.tsv`。

| 依据 | 基础本数 | 说明 |
|---|---|---|
| 截图确认 | 21 | 其中 6 个是全文比对没有认出来的：律藏 ပါစိတ်（ဘုရားကြီးမူ）、大品（ဝေယံဘုံသာမူ）、小品（စံကျောင်းမူ）、长部大品（နေရင်းမူ）、分别论与论事（ရာဇဂုရုမူ） |
| 全文比对确认 | 50 | 截图不可用，或截图偏低（可能缺开头） |
| 截图存疑（相对得分 0.35–0.6） | 9 | 中部 / 相应部根本（သာသနာရေးမူ?）、附随根本（ဘာသာဋီကာ?）、界论根本、长部巴提卡品义注、无碍解道根本 |
| 无法确认 | 19 | 波罗夷根本、长部戒蕴品和巴提卡品根本、增支根本部分分册、中部根本第一册、相应部根本第一、三册、小部若干、双论 1–2 册、譬喻与佛种姓义注、Sāratthadīpanī 第一册 |

波罗夷根本基础本（= bio 001 = WikiPali `bhurākrī`）与 app 里的三种波罗夷版本（ဘုရားကြီးမူ、ပခုက္ကူမူ、ဘာသာဋီကာ）相对得分都只有 0.11–0.14，应是 app 没有收录的第四种本子。msy-elibrary 书目里列有波罗夷的 miuthi 本，可作为候选。

另外，`attha_ku_02_01/02`（法句义注）和 `annya_bi_03/04`（清净道论大复注）这几个基础本，palimyanmarpitaka 自己标了 ဘာဋီ、မဟာစည်，表里直接沿用。

## 6. WikiPali 补全候选

### 6.1 完成度偏低、另外两个来源有同版本文本（63 条）

筛选条件：完成度 < 0.9，版本置信度为确定或很可能。“可用于补全的文本”中，`pmp/` 指 `palimyanmarpitaka/raw/<id>.html`，`bio/` 指 `bio/NsyUni/<id>.txt`。

{{TABLE_COMPLETION}}

### 6.2 WikiPali 完全没有缅文 nissaya、但另外两个来源有文本的书

按 WikiPali `books` 的一级章节逐行列出，顺序同 `books`（按 book、paragraph 排序）。只列 WikiPali 上该章节没有缅文 nissaya channel（或各 channel 完成度都低于 0.02）、而 palimyanmarpitaka 或 bio 有对应文本的章节。章节与文件的对应关系是人工核定的，依据书名、分册和 palimyanmarpitaka 的巴利页范围（`analysis/build_report_tables.py` 中的 `MISSING_MAP`）。

- 基础本的版本取第 5.5 节的综合结论；
- 带版本名的本子直接取 palimyanmarpitaka 的标签；
- bio 属于某个基础本时，沿用基础本的结论。

{{TABLE_MISSING}}

三个来源都没有的书：增支、中部、相应部的复注（181–199），论藏的随复注（175、176），Vinayavinicchaya 及其复注（200、201），Pācityādiyojanā（202），等等。

## 7. bio 文件总表

“palimyanmarpitaka 基础本”一栏为空时，表示该文件不属于 palimyanmarpitaka 基础本；括号里是最接近的 palimyanmarpitaka 文件及包含度。“与基础本字差异率”只对属于基础本的文件计算。

{{TABLE_BIO}}

## 8. 局限

- **得分依赖录入质量。** 同一版本的两份独立录入，20 字片段包含度只有 0.4–0.7，所以“相近版本(存疑)”里可能混有错误率较高的同一版本。律藏、长部、相应部根本这几组，建议人工抽几段释文对照，或者找到对应 PDF 再确认。
- **palimyanmarpitaka 基础本本身没有版本名。** 基础本的版本，只能通过“与某个版本本子相同”来间接推断。palimyanmarpitaka 没有收录的版本（例如中部根本的基础本），本报告无法命名。
- **WikiPali 样本是每章开头约 300 字。** 一个 channel 如果在同一本书里混用多个版本，可能判断不出来。
- **截图 OCR 有噪声。** 截图只用于验证 palimyanmarpitaka 标签（112/114 一致），没有直接作为版本判定依据。

## 9. 复现

| 步骤 | 脚本 | 产出 |
|---|---|---|
| 下载 palimyanmarpitaka 全部文件 | （一次性 curl，清单在 `palimyanmarpitaka/nissaya_downloads.json`） | `palimyanmarpitaka/raw/` |
| 截图 OCR | `analysis/ocr_screenshots.sh` | `work/ocr/` |
| 截图 ↔ 文本匹配 | `analysis/match_screenshots.py` | `reports/screenshot_match.tsv` |
| bio ↔ palimyanmarpitaka 包含度 | `analysis/doc_overlap.py` | `reports/bio_vs_pmp.tsv` |
| bio ↔ palimyanmarpitaka 逐字差异 | `analysis/bio_pmp_diff.py` | `reports/bio_vs_pmp_quality.tsv`、`work/diff/` |
| WikiPali 完成度 | `analysis/wikipali_nissaya_progress.py` | `reports/wikipali_nissaya_progress.tsv` |
| WikiPali 样本 ↔ 来源 | `analysis/wikipali_vs_corpus.py` | `reports/wikipali_vs_corpus.tsv` |
| 版本推断汇总 | `analysis/edition_infer.py` | `reports/edition_map.tsv`、`reports/wikipali_edition_map.tsv` |
| 截图判定基础本版本 | `analysis/base_vs_screenshots.py` | `reports/base_vs_app_screenshots.tsv`、`reports/base_edition_final.tsv` |
| 补全候选 | `analysis/completion_candidates.py` | `reports/completion_candidates.tsv` |
| 报告表格 | `analysis/build_report_tables.py` | 本文第 4、6、7 节 |
