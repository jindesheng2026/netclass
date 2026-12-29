# -*- coding: utf-8 -*-
"""答案卷抽取原型（dry）：从答案卷正文抽「题号->答案」，与学生卷 seq 对齐，统计可补条数。
输出 data\export\答案卷抽取_试跑.csv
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
TABLE_HEAD = re.compile(r'^\s*题\s*号\s*[：:]?\s*((?:\d{1,3}[\s、,，]*)+)$')
TABLE_ANS = re.compile(r'^\s*答\s*案\s*[：:]?\s*((?:[A-E]{1,6}[\s、,，]*)+)$')


def pull(lines):
    """返回 {题号: 答案}，后出现的覆盖先出现的（答案区通常在后半段）"""
    d = {}
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        m = TABLE_HEAD.match(s)
        if m and i + 1 < len(lines):
            nums = [int(x) for x in re.findall(r'\d{1,3}', m.group(1))]
            nxt = TABLE_ANS.match(lines[i + 1].strip())
            if nxt and len(nums) >= 3:
                letters = re.findall(r'[A-E]{1,6}', nxt.group(1))
                for n, a in zip(nums, letters):
                    d.setdefault(n, a)
                continue
        for m in PAIR_INLINE.finditer(s):
            n, a = int(m.group(1)), m.group(2)
            if len(a) <= 4:
                d[n] = a
    return d


out = open(r"data\export\答案卷抽取_试跑.csv", "w", encoding="utf-8-sig", newline="")
w = csv.writer(out)
w.writerow(["ans_rid", "std_rid", "subject", "got", "std_noanswer", "would_fill", "std_q", "ans_name", "std_name"])

tot_got = tot_fill = 0
rows = pairs[:60]
for p in rows:
    a = c.execute("SELECT id,name,path FROM resources WHERE id=?", (int(p["ans_rid"]),)).fetchone()
    try:
        lines, _ = extract_text_lines(a["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception as e:
        print("读失败", a["id"], e)
        continue
    d = pull(lines)
    std = c.execute("SELECT seq,has_answer FROM questions WHERE resource_id=?", (int(p["std_rid"]),)).fetchall()
    fill = sum(1 for q in std if q["has_answer"] == 0 and q["seq"] in d)
    tot_got += len(d)
    tot_fill += fill
    w.writerow([p["ans_rid"], p["std_rid"], p["subject"], len(d), p["std_noanswer"], fill, p["std_q"],
                p["ans_name"][:40], p["std_name"][:40]])
out.close()
print("试跑 %d 对 | 抽出答案条数合计 %d | 可补题 %d" % (len(rows), tot_got, tot_fill))
