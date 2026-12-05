"""bio ↔ palimyanmarpitaka 全文字符级差异，评估两者质量差异与关系。

两边先去掉页码/排版标记、统一分隔符（~ = ၊ ။ 及空白、标点全部去掉）、NFC，
得到“纯字母串”；每个字符一行写入临时文件，用 GNU diff 求差异块（Myers 算法，快）。
差异块分类：
  同字异序      两边字符集合相同、顺序不同（多为 Zawgyi→Unicode 转换的排序问题）
  1-2 字        单字级替换/增删（录入笔误、拼写变体）
  3-10 字       词级差异
  11-200 字     短语/句级
  >200 字       整段缺失或增补（漏录、重复录入）
输出：
  reports/bio_vs_pmp_quality.tsv    每对文件的统计
  work/diff/<bio>.txt               差异样例（带上下文）
用法：python3 -I analysis/bio_pmp_diff.py 001:mula_vi_01 006:attha_vi_01_01 ...
     或 python3 -I analysis/bio_pmp_diff.py - < pairs.txt（每行一对，路径可含空格）
     （pmp 一侧可写 html-nissaya 下的相对路径）
"""
import collections
import html
import pathlib
import re
import subprocess
import sys
import tempfile
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = re.compile(r"\((?:နှာ|စာမျက်နှာ)\s*-\s*[၀-၉0-9]+\)|\[စာမျက်နှာ-[၀-၉0-9]+\]|\[[^\]]*\]\([^)]*\)"
                  r"|\+ဝ၅|_ဝ၅|ဝဝ၁\+|[၀-၉0-9]+\+\+|By \[.*?\n")
DROP = re.compile(r"[^က-႟]")  # 只留缅文区块（含缅文数字）
DIGIT = re.compile(r"[၀-၉၊။]")


def text_bio(n):
    return (ROOT / f"bio/NsyUni/{n}.txt").read_text(encoding="utf-8")


def text_pmp(pid):
    p = ROOT / f"palimyanmarpitaka/raw/{pid}.html"
    if not p.exists():
        p = ROOT / "html-nissaya" / pid
    s = p.read_text(encoding="utf-8")
    if p.suffix == ".html":
        s = re.sub(r"<head.*?</head>", "", s, flags=re.S)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return s


def key(s):
    s = unicodedata.normalize("NFC", MARK.sub(" ", s)).replace("\u1040", "\u101D")  # ၀(数字零)常被当作 ဝ
    return DIGIT.sub("", DROP.sub("", s))


def hunks(a, b):
    with tempfile.TemporaryDirectory() as d:
        fa, fb = pathlib.Path(d, "a"), pathlib.Path(d, "b")
        fa.write_text("\n".join(a) + "\n", encoding="utf-8")
        fb.write_text("\n".join(b) + "\n", encoding="utf-8")
        r = subprocess.run(["diff", "--minimal", fa, fb], capture_output=True, text=True)
    rx = re.compile(r"^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$")
    for line in r.stdout.splitlines():
        m = rx.match(line)
        if not m:
            continue
        a1, a2, op, b1, b2 = m.groups()
        a1, b1 = int(a1), int(b1)
        a2, b2 = int(a2 or a1), int(b2 or b1)
        if op == "a":
            yield a1, a1, b1 - 1, b2   # 插入：a 侧空
        elif op == "d":
            yield a1 - 1, a2, b1, b1   # 删除：b 侧空
        else:
            yield a1 - 1, a2, b1 - 1, b2


def classify(x, y):
    n = max(len(x), len(y))
    if x and y and sorted(x) == sorted(y):
        return "同字异序"
    if n <= 2:
        return "1-2字"
    if n <= 10:
        return "3-10字"
    if n <= 200:
        return "11-200字"
    return ">200字"


def run(bio, pid, out):
    a, b = key(text_bio(bio)), key(text_pmp(pid))
    st = collections.Counter(bio字数=len(a), pmp字数=len(b))
    chars = collections.Counter()
    samples = collections.defaultdict(list)
    for a1, a2, b1, b2 in hunks(a, b):
        x, y = a[a1:a2], b[b1:b2]
        c = classify(x, y)
        st[c] += 1
        st["bio差异字数"] += len(x)
        st["pmp差异字数"] += len(y)
        if c == ">200字":
            st["bio独有大块字数"] += len(x) if not y else 0
            st["pmp独有大块字数"] += len(y) if not x else 0
        if c in ("1-2字", "同字异序"):
            chars[(x, y)] += 1
        if len(samples[c]) < 40:
            samples[c].append((a[max(a1 - 15, 0):a1], x, y, a[a2:a2 + 15]))
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# {bio} ↔ {pid}\n\n## 最常见的单字差异（bio → pmp）\n")
        for (x, y), n in chars.most_common(40):
            f.write(f"{n}\t[{x}] → [{y}]\n")
        for c, ss in samples.items():
            f.write(f"\n## {c}\n")
            for pre, x, y, post in ss:
                f.write(f"…{pre}【bio:{x[:300]}｜pmp:{y[:300]}】{post}…\n")
    st["top_chars"] = "; ".join(f"[{x}]→[{y}]×{n}" for (x, y), n in chars.most_common(8))
    return st


COLS = ["bio字数", "pmp字数", "bio差异字数", "pmp差异字数", "同字异序", "1-2字", "3-10字", "11-200字", ">200字",
        "bio独有大块字数", "pmp独有大块字数", "top_chars"]


def main():
    (ROOT / "work/diff").mkdir(parents=True, exist_ok=True)
    rep = ROOT / "reports/bio_vs_pmp_quality.tsv"
    new = not rep.exists()
    with open(rep, "a", encoding="utf-8") as f:
        if new:
            f.write("bio\tpmp\t" + "\t".join(COLS) + "\n")
        args = [l.strip() for l in sys.stdin if l.strip()] if sys.argv[1:] == ["-"] else sys.argv[1:]
        for arg in args:
            bio, pid = arg.split(":", 1)
            st = run(bio, pid, ROOT / f"work/diff/{bio}.txt")
            f.write(f"{bio}\t{pid}\t" + "\t".join(str(st.get(c, 0)) for c in COLS) + "\n")
            f.flush()
            print(bio, pid, {k: st[k] for k in COLS[:11]}, file=sys.stderr)


if __name__ == "__main__":
    main()
