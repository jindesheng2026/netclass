# -*- coding: utf-8 -*-
"""量化：命中卷里「题号序列能否唯一对齐库内题」。抽样 800 卷。"""
import sqlite3, sys, os, re, random, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = c.execute("""
  SELECT r.id, r.name, r.path, COUNT(*) n
  FROM questions q JOIN resources r ON r.id=q.resource_id
  WHERE q.has_answer=0 AND r.parse_status IN ('parsed','noanswer') AND r.answer_count=0
  GROUP BY r.id ORDER BY r.id
""").fetchall()
random.seed(11)
sample = random.sample(rows, 800) if len(rows) > 800 else rows

ONLY = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})\s*$')
NEXT = re.compile(r'^\s*(【\s*(分析|解析|详解|答案|点睛|考点)\s*】|(分析|解析|详解|点睛)\s*[：:])')

stat = {"ok": 0, "dup": 0, "gap": 0, "noq": 0}
detail = []
for r in sample:
    try:
        lines, _ = extract_text_lines(r["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        continue
    nums = []
    for j, ln in enumerate(lines[:-1]):
        m = ONLY.match(ln)
        if m and NEXT.match(lines[j + 1] or ''):
            nums.append(int(m.group(1)))
    if not nums:
        continue
    seqs = set(x["seq"] for x in c.execute("SELECT seq FROM questions WHERE resource_id=?", (r["id"],)).fetchall())
    kind = "ok"
    if len(set(nums)) != len(nums):
        kind = "dup"
    elif sorted(nums) != list(range(1, len(nums) + 1)):
        kind = "gap"
    if not (set(nums) & seqs):
        kind = "noq"
    stat[kind] += 1
    detail.append((r["id"], kind, len(nums), len(seqs), r["name"][:38]))

print("抽样", len(sample), "卷 | 命中卷分型:", stat, "| 命中卷", len(detail))
for d in detail[:14]:
    print(" ", d)
