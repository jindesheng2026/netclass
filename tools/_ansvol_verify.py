# -*- coding: utf-8 -*-
"""黄金核对：学生卷本身带答案的题，用从答案卷抽出来的答案逐题比对，算一致率。
只读。输出 data\export\答案卷抽取_核对.csv
"""
import sqlite3, sys, os, re, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
pairs = [p for p in csv.DictReader(open(r"data\export\答案卷配对_候选.csv", encoding="utf-8-sig"))
         if int(p["std_ans"]) > 0]
print("可比对的卷对:", len(pairs))

PAIR_INLINE = re.compile(r'[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})(?![A-Za-z0-9])')
TABLE_HEAD = re.compile(r'^\s*题\s*号\s*[：:]?\s*((?:\d{1,3}[\s、,，]*)+)$')
TABLE_ANS = re.compile(r'^\s*答\s*案\s*[：:]?\s*((?:[A-E]{1,6}[\s、,，]*)+)$')
ANS_HEAD = re.compile(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案)\s*[：:]?\s*$')


def pull(lines):
    d = {}
    st = 0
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
        for m in PAIR_INLINE.finditer(s):
            a = m.group(2)
            if len(a) <= 4:
                d[int(m.group(1))] = a
    return d


out = open(r"data\export\答案卷抽取_核对.csv", "w", encoding="utf-8-sig", newline="")
w = csv.writer(out)
w.writerow(["ans_rid", "std_rid", "subject", "seq", "src", "db", "verdict", "name"])
same = diff = 0
bad = []
for p in pairs:
    a = c.execute("SELECT path,name FROM resources WHERE id=?", (int(p["ans_rid"]),)).fetchone()
    try:
        lines, _ = extract_text_lines(a["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        continue
    d = pull(lines)
    std = c.execute("SELECT seq,answer FROM questions WHERE resource_id=? AND trim(coalesce(answer,''))<>''",
                    (int(p["std_rid"]),)).fetchall()
    for q in std:
        src = d.get(q["seq"])
        if not src:
            continue
        db = re.sub(r'[^A-E]', '', (q["answer"] or "").upper())
        if not db:
            continue
        v = "same" if src == db else ("same" if set(src) == set(db) else "diff")
        if v == "same":
            same += 1
        else:
            diff += 1
            bad.append((p["ans_rid"], p["std_rid"], q["seq"], src, db))
        w.writerow([p["ans_rid"], p["std_rid"], p["subject"], q["seq"], src, db, v, (p["std_name"] or "")[:40]])
out.close()
tot = same + diff
print("可比对 %d 条 | 一致 %d | 不一致 %d | 一致率 %.1f%%" % (tot, same, diff, 100.0 * same / max(1, tot)))
for b in bad[:12]:
    print("  不一致: ans卷%s -> 学生卷%s seq%s 抽到%s 库里%s" % b)
