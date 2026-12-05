# nissaya-app 封面图提取结果

从 `nissaya-books/nissaya-app` 下 289 个缅文 nissaya（巴利三藏缅文逐词解释本）扫描 PDF 中，
提取**每本前 2 页**（封面 + 版权/扉页）为 PNG，并与各子目录自带的 sqlite 库关联出书名。

- 生成日期：2026-12-05
- 图片总数：**578** 张（289 × 2），约 165M
- 源目录：`../nissaya-books/nissaya-app`（`nissaya-books` 是指向移动硬盘的软链接，不在时脚本无法重跑）
- 生成脚本：`../extract_first_pages.sh`、`../build_manifest.py`

## 目录结构

```
nissaya-app/
├── README.md
├── manifest.tsv          ← 书名对照表（主要产物，见下）
├── _extract.log          ← 提取日志，空 = 无失败、无缺页
├── _longname_map.tsv     ← 被截断的超长文件名 → 原 PDF 名
├── attha_Nissaya/        162 本 ×2 = 324 张，67M
├── pali_nissaya/          85 本 ×2 = 170 张，45M
└── tika_nissaya/          42 本 ×2 =  84 张，54M
```

图片命名：`<子目录>/<原PDF文件名去扩展名>_p1.png` / `_p2.png`，子目录结构与源一致。

## manifest.tsv

每行一个 PDF，共 289 行，制表符分隔，UTF-8。列：

| 列 | 说明 |
|---|---|
| `目录` | attha_Nissaya / pali_nissaya / tika_nissaya |
| `id` | PDF 文件名的数字前缀，等于库中 `nsybook.id` |
| `版本名(缅)` `版本名(转写)` | 该 nissaya 的**版本名**（寺院/译者本），如 `မအူ (ပ)` 马乌本·第一册 |
| `所注典籍(缅)` `所注典籍(转写)` | 被注释的典籍全名，如 `ပါရာဇိကကဏ္ဍအဋ္ဌကထာ (ပ)` / `pārājikakaṇḍaaṭṭhakathā (pa)` |
| `分类(缅)` `分类(转写)` | 典籍简称，如 `ပါရာ (ပ)` / `pārā (pa)` |
| `总页数` | 该 nissaya 全书页数 |
| `在库中` | `Y` = 库中有记录；`N` = 库中查不到，书名需从 `pdf` 列的文件名解析 |
| `pdf` | 原 PDF 文件名 |
| `封面图1` `封面图2` | 对应 PNG 的相对路径 |

**覆盖情况**：237/289 条能在库中查到书名。

| 子目录 | PDF 数 | 库中有记录 |
|---|---|---|
| pali_nissaya | 85 | 85 ✅ |
| attha_Nissaya | 162 | 120（003/004/007/011/012/015/019…115–128 等 42 个缺） |
| tika_nissaya | 42 | 32（037–046 共 10 个缺） |

库文件日期为 2022-02，比 PDF 收录旧，所以后加的书查不到。这 52 个 PDF 的文件名本身带缅文书名，
例如 `116- ဝိသုဒ္ဓိမဂ်နိဿယသစ် (ပ) ရွှေစေတီ`（清净道论新 nissaya 第一册·瑞泽谛本）。

> `name_en` / `category_en` 是机器转写，**质量不可靠**：缅文辅音组合常漏转（`မအူ` → `maaူ`、
> `ဘုရားကြီးမူ` → `bhurā"kaြီ"mū`）。纯巴利词如 `bhāṭī (pa)`、`vimativinodanīṭīkā` 尚可用。

## 源库结构（`*.db`，三个子目录各一个）

| 表 | 说明 |
|---|---|
| `nsybook` | 一行一部 nissaya：`id`（= PDF 编号）、`name` 版本名、`category` 所属典籍、`pagecount` |
| `atthabook` / `palibook` / `tikabook` | 被注释典籍：`id`、`name` 全名、`first_page`/`last_page` |
| `pagematch` | nissaya 页码 ↔ 原典页码逐页对照 |
| `nsy_old` | `nsyid → bookid` 归属及起止页（pali 库无此表，改用 `pagematch` 关联） |

典籍全名的取法（attha / tika）：

```sql
select n.nsyid, k.name as 版本名, b.name as 所注典籍
from nsy_old n join nsybook k on k.id = n.nsyid
               left join atthabook b on b.id = n.bookid;
```

pali 库用 `pagematch` 代替 `nsy_old`：

```sql
select distinct p.nsyid, k.name, b.name
from pagematch p join nsybook k on k.id = p.nsyid
                 left join palibook b on b.id = p.bookid;
```

## 重跑

```bash
./extract_first_pages.sh            # 已有结果自动跳过
FORCE=1 ./extract_first_pages.sh    # 强制重新提取
PAGES=3 ./extract_first_pages.sh    # 改为前 3 页
python3 build_manifest.py           # 重建 manifest.tsv
```

依赖 poppler-utils（`pdfimages`、`pdftoppm`）与 python3。

### 提取策略

1. 优先 `pdfimages -png -f N -l N`，**直接取出页面内嵌的扫描图**，不重编码，保留原始质量
   （这批 PDF 绝大多数一页 = 一张 jbig2/jpeg 扫描图）。
2. 若某页抽出的图不是正好 1 张（抽取失败，或页面由多张图拼成、带二维码/logo 水印叠加），
   回退 `pdftoppm -r 150` **渲染整页**，保证一页一张且版面完整。tika_nissaya 的
   012、013、037、038、039 第 2 页属于这种情况。

### 两个已知坑（脚本已处理）

- **文件名超长**：`pali_nissaya/60015(...)`、`60016(...)` 两个缅文文件名达 267/268 字节，
  加后缀后超出 ext4 的 255 字节上限，`mv` 会失败。脚本按字节安全截断并加 8 位 md5，
  对照关系记在 `_longname_map.tsv`。
- **文件名含 `[` `]`**：如 `...[Full].pdf`、`...[wininnwa].pdf`，用 glob 判断文件是否存在会误判，
  脚本改用 `[ -e ]` 精确判断。
