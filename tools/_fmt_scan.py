# -*- coding: utf-8 -*-
"""扫描「题号+答案紧跟长解析」形态：原文里 `2．B` 单独成行、下一行以【分析】/【解析】等开头，
但库内该题 has_answer=0。先抽样看清形态与命中率。"""
import sqlite3, sys, os, re, csv, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = c.execute("""
  SELECT r.id, r.name, r.path, r.subject, COUNT(*) n
  FROM questions q JOIN resources r ON r.id=q.resource_id
  WHERE q.has_answer=0 AND r.parse_status IN ('parsed','noanswer') AND r.answer_count=0
  GROUP BY r.id ORDER BY r.id
""").fetchall()
print("候选卷:", len(rows))
random.seed(7)
sample = rows if len(rows) <= 400 else random.sample(rows, 400)

ONLY = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})\s*$')
NEXT = re.compile(r'^\s*(【\s*(分析|解析|详解|答案|点睛|考点)\s*】|(分析|解析|详解|点睛)\s*[：:]|【\s*分析\s*\])')
hits = []
volhit = 0
for i, r in enumerate(sample, 1):
    try:
        lines, _ = extract_text_lines(r["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        continue
    got = []
    for j, ln in enumerate(lines[:-1]):
        m = ONLY.match(ln)
        if not m:
            continue
        if NEXT.match(lines[j + 1] or ''):
            got.append((j, m.group(1), m.group(2), (lines[j + 1] or '')[:30]))
    if got:
        volhit += 1
        hits.append((r["id"], r["subject"], r["name"][:40], len(got), got[:3]))

print("抽样 %d 卷，命中 %d 卷，命中卷均 %.1f 处" % (len(sample), volhit, sum(h[3] for h in hits) / max(1, volhit)))
for h in hits[:12]:
    print(h[0], h[1], h[2], "处数", h[3], h[4])
