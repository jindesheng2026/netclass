# -*- coding: utf-8 -*-
import sqlite3, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines
c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rid = 9328
for q in c.execute("SELECT seq,qtype,substr(stem,1,64) s,answer,has_answer FROM questions WHERE resource_id=? AND seq BETWEEN 9 AND 13 ORDER BY seq", (rid,)):
    print("第%-3s %-6s 答[%s] %s" % (q["seq"], q["qtype"], q["answer"], q["s"].replace("\n", " ")))
res = c.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()
lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
print("\n--- 原文答案段 11/12/13 附近 ---")
st = None
for i, ln in enumerate(lines):
    if re.match(r'^\s*(参考答案|答案)', ln.strip()) and i > len(lines) * 0.3:
        st = i
        break
for ln in lines[st:st + 120]:
    t = ln.strip()
    if re.match(r'^\s*(1[0-3])\s*[．.、]', t):
        print("  |", t[:80])
print("\n--- 原文题目第 10/11/12 题题干 ---")
n = 0
for i, ln in enumerate(lines[:st]):
    if re.match(r'^\s*(1[0-2])\s*[．.、]', ln.strip()):
        print("  |", ln.strip()[:80])
        n += 1
    if n > 6:
        break
