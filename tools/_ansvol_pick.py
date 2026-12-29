# -*- coding: utf-8 -*-
"""严选：只保留结构可校验的配对，估算真实可补条数。只读。
A 有黄金样本：学生卷已有答案的题，与答案卷抽取结果 100% 一致（≥2 条）
B 无黄金样本：学生卷 seq 连续 1..n，答案卷题号覆盖 1..m 且 0.7n ≤ m ≤ 1.3n
输出 data\export\答案卷配对_严选.csv
"""
import sqlite3, sys, os, re, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
pairs = list(csv.DictReader(open(r"data\export\答案卷配对_候选.csv", encoding="utf-8-sig")))

PAIR_INLINE = re.compile(r'[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})(?![A-Za-z0-9])')
PAIR_MARK = re.compile(r'(\d{1,3})\s*[.．、]\s*【\s*答\s*案\s*】\s*([A-E]{1,6})(?![A-Za-z0-9])')
RANGE = re.compile(r'(\d{1,3})\s*[-—~至到]\s*(\d{1,3})\s*[：:、]?\s*([A-E]{2,24})(?![A-Za-z])')
TABLE_HEAD = re.compile(r'^\s*题\s*号\s*[：:]?\s*((?:\d{1,3}[\s、,，]*)+)$')
TABLE_ANS = re.compile(r'^\s*答\s*案\s*[：:]?\s*((?:[A-E]{1,6}[\s、,，]*)+)$')
ANS_HEAD = re.compile(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案)\s*[：:]?\s*$')


def pull(lines):
    d, st = {}, 0
    for i, ln in enumerate(lines):
        if ANS_HEAD.match(ln.strip()) and i > len(lines) * 0.25:
            st = i
            break
    body = lines[st:] if st else lines
    for i, ln in enumerate(body):
        s = ln.strip()
        if not s:
            continue
        m = TABLE_HEAD.match(s)
        if m and i + 1 < len(body):
            nums = [int(x) for x in re.findall(r'\d{1,3}', m.group(1))]
            nxt = TABLE_ANS.match(body[i + 1].strip())
            if nxt and len(nums) >= 3:
                for n, a in zip(nums, re.findall(r'[A-E]{1,6}', nxt.group(1))):
                    d.setdefault(n, a)
                continue
        for m in RANGE.finditer(s):
            a, b, letters = int(m.group(1)), int(m.group(2)), m.group(3)
            if 0 < b - a + 1 == len(letters) and len(letters) <= 20:
                for k, ch in enumerate(letters):
                    d.setdefault(a + k, ch)
                break
        for m in PAIR_MARK.finditer(s):
            if len(m.group(2)) <= 4:
                d[int(m.group(1))] = m.group(2)
        for m in PAIR_INLINE.finditer(s):
            if len(m.group(2)) <= 4:
                d[int(m.group(1))] = m.group(2)
    return d


rows = []
for p in pairs:
    a = c.execute("SELECT path,name FROM resources WHERE id=?", (int(p["ans_rid"]),)).fetchone()
    try:
        lines, _ = extract_text_lines(a["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        continue
    d = pull(lines)
    if not d:
        continue
    std = c.execute("SELECT seq,answer,has_answer FROM questions WHERE resource_id=? ORDER BY seq",
                    (int(p["std_rid"]),)).fetchall()
    if not std:
        continue
    n = len(std)
    seqs = [q["seq"] for q in std]
    contiguous = (seqs == list(range(1, n + 1)))
    # 黄金比对
    cmp_n = cmp_ok = 0
    for q in std:
        if q["has_answer"] != 1:
            continue
        src = d.get(q["seq"])
        if not src:
            continue
        db = re.sub(r'[^A-E]', '', (q["answer"] or "").upper())
        if not db:
            continue
        cmp_n += 1
        if set(src) == set(db):
            cmp_ok += 1
    m = max(d)
    if cmp_n >= 2:
        mode = "A" if cmp_ok == cmp_n else "REJ"
    elif contiguous and 0.7 * n <= m <= 1.3 * n:
        mode = "B"
    else:
        mode = "REJ"
    fill = [q["seq"] for q in std if q["has_answer"] == 0 and q["seq"] in d]
    rows.append([p["ans_rid"], p["std_rid"], p["subject"], mode, n, len(d), m,
                 cmp_n, cmp_ok, len(fill), p["ans_name"][:50], p["std_name"][:50], ",".join(map(str, fill[:12]))])

with open(r"data\export\答案卷配对_严选.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ans_rid", "std_rid", "subject", "mode", "std_q", "got", "max_no",
                "cmp_n", "cmp_ok", "fill_n", "ans_name", "std_name", "fill_seqs"])
    w.writerows(rows)

A = [r for r in rows if r[3] == "A"]
B = [r for r in rows if r[3] == "B"]
R = [r for r in rows if r[3] == "REJ"]
print("配对 %d 对 | A类(黄金100%%一致) %d 对 可补 %d 题 | B类(结构校验) %d 对 可补 %d 题 | 拒 %d 对"
      % (len(rows), len(A), sum(r[9] for r in A), len(B), sum(r[9] for r in B), len(R)))
print("合计可补:", sum(r[9] for r in A) + sum(r[9] for r in B))
for r in (A + B)[:10]:
    print(" ", r[0], r[1], r[3], "题%d 抽%d 补%d" % (r[4], r[5], r[9]), r[10][:26])
