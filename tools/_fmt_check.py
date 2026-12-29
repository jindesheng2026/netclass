# -*- coding: utf-8 -*-
"""严格版核对：命中卷里「题号+答案」位置 vs 库内题（seq/题干头/has_answer），看能不能安全配对。"""
import sqlite3, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
ONLY = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})\s*$')
NEXT = re.compile(r'^\s*(【\s*(分析|解析|详解|答案|点睛|考点)\s*】|(分析|解析|详解|点睛)\s*[：:])')

for rid in (57123, 53529):
    r = c.execute("SELECT name,path FROM resources WHERE id=?", (rid,)).fetchone()
    qs = c.execute("SELECT seq,substr(stem,1,46) s,has_answer FROM questions WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()
    print("\n==== 卷", rid, r["name"][:50], "库内题数", len(qs))
    for q in qs[:16]:
        print("   seq%-3d ans=%d %s" % (q["seq"], q["has_answer"], (q["s"] or "").replace("\n", " ")[:44]))
    lines, _ = extract_text_lines(r["path"], media_dir=None, prefix='r')
    lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    print("   -- 原文命中 --")
    k = 0
    for j, ln in enumerate(lines[:-1]):
        m = ONLY.match(ln)
        if m and NEXT.match(lines[j + 1] or ''):
            k += 1
            print("   [%d] 行%d 题号%s 答案%s | 解析: %s" % (k, j, m.group(1), m.group(2), (lines[j + 1] or '')[:34]))
            if k >= 16:
                break
