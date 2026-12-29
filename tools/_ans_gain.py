# -*- coding: utf-8 -*-
"""答案回填效果：按科目 × 是否进可抽池"""
import sqlite3, sys, csv, os, collections
sys.stdout.reconfigure(encoding="utf-8")
E = r"E:\jin\netclass\data\export"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row

rows = list(csv.DictReader(open(os.path.join(E, "答案回填_明细.csv"), encoding="utf-8-sig")))
print("已处理卷:", len(rows))
by = collections.defaultdict(lambda: dict(卷=0, 原题=0, 原答案=0, 现答案=0, 补回=0, 有补卷=0, 可抽=0))
for r in rows:
    b = by[r["subject"] or "(空)"]
    b["卷"] += 1
    b["原题"] += int(r["q_before"] or 0)
    b["原答案"] += int(r["a_before"] or 0)
    b["现答案"] += int(r["a_new"] or 0)
    b["补回"] += int(r["filled"] or 0)
    if int(r["filled"] or 0):
        b["有补卷"] += 1
print()
print(f"{'科目':6}{'卷':>6}{'补回答案':>9}{'有补回卷':>9}{'现可出卷题':>10}")
for k, v in sorted(by.items(), key=lambda x: -x[1]["补回"]):
    print(f"{k:6}{v['卷']:>6}{v['补回']:>9}{v['有补卷']:>9}")

# 全库现状
q = c.execute("""SELECT
  (SELECT COUNT(*) FROM questions) total,
  (SELECT COUNT(*) FROM questions WHERE has_answer=1) has,
  (SELECT COUNT(*) FROM questions WHERE pickable=1) pick,
  (SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1) pick_has""").fetchone()
print()
print("全库：题 %d / 有答案 %d / 可抽 %d / 可抽且有答案 %d" % (q["total"], q["has"], q["pick"], q["pick_has"]))
print()
print("补回的答案里，落在可抽池的：")
tot = 0
for r in rows:
    if int(r["filled"] or 0) == 0:
        continue
    n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1 AND pickable=1",
                  (int(r["rid"]),)).fetchone()[0]
    tot += n
print("  这些卷「可抽且有答案」共 %d 道（含原本就有的）" % tot)
