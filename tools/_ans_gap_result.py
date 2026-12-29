# -*- coding: utf-8 -*-
"""答案段漏抓（791 卷）专项结果 + 全库口径"""
import sqlite3, sys, csv, os, collections
sys.stdout.reconfigure(encoding="utf-8")
E = r"E:\jin\netclass\data\export"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row

sc = {int(r["rid"]): r for r in csv.DictReader(open(os.path.join(E, "答案漏抓_扫描.csv"), encoding="utf-8-sig"))}
gap = {k for k, v in sc.items() if v["verdict"] in ("strong", "weak")}
rows = list(csv.DictReader(open(os.path.join(E, "答案回填_明细.csv"), encoding="utf-8-sig")))
mine = [r for r in rows if int(r["rid"]) in gap]
print("漏抓卷(strong+weak):", len(gap), " 已回填:", len(mine))
print("补回答案:", sum(int(r["filled"] or 0) for r in mine),
      " 有补回卷:", sum(1 for r in mine if int(r["filled"] or 0) > 0))
by = collections.defaultdict(lambda: [0, 0, 0])
for r in mine:
    b = by[r["subject"] or "(空)"]
    b[0] += 1
    b[1] += int(r["filled"] or 0)
    if int(r["filled"] or 0):
        b[2] += 1
for k, v in sorted(by.items(), key=lambda x: -x[1][1]):
    print(f"  {k:5} 卷 {v[0]:4} 补回 {v[1]:5} 有补卷 {v[2]:3}")
print("noanswer→parsed:", sum(1 for r in mine if r["status_before"] != r["status_after"]))

print()
print("== 全库现状 ==")
for row in c.execute("SELECT parse_status, COUNT(*), SUM(question_count), SUM(answer_count) FROM resources GROUP BY 1 ORDER BY 2 DESC"):
    print("  ", tuple(row))
q = c.execute("SELECT COUNT(*) t, SUM(has_answer=1) h, SUM(pickable=1) p, SUM(pickable=1 AND has_answer=1) ph FROM questions").fetchone()
print("  题 %d / 有答案 %d / 可抽 %d / 可抽且有答案 %d" % tuple(q))

print()
print("== 四科现状：无答案题还剩多少 ==")
for row in c.execute("""SELECT r.subject, COUNT(q.id) qn, SUM(CASE WHEN q.has_answer=0 THEN 1 ELSE 0 END) na,
       SUM(CASE WHEN q.has_answer=0 AND q.pickable=1 THEN 1 ELSE 0 END) na_pick
FROM resources r JOIN questions q ON q.resource_id=r.id
WHERE r.parse_status IN ('parsed','noanswer','visual') GROUP BY 1 ORDER BY na DESC"""):
    print(f"  {row[0] or '(空)':5} 题 {row[1]:7} 无答案 {row[2]:7} 其中可抽 {row[3]:7}")
