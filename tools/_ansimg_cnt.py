# -*- coding: utf-8 -*-
"""按上次「答案图修复」备份里的卷号重算 answer_count（questions 已改，这一步补统计）"""
import os, glob, json, sqlite3
os.chdir(r"E:\jin\netclass")
bp = sorted(glob.glob(r"data\backup\答案图修复_*.json"))[-1]
data = json.load(open(bp, encoding="utf-8"))
rids = sorted({d["rid"] for d in data})
conn = sqlite3.connect(r"data/app.db", timeout=60)
before = {r: conn.execute("SELECT answer_count FROM resources WHERE id=?", (r,)).fetchone()[0]
          for r in rids}
for r in rids:
    n = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1",
                     (r,)).fetchone()[0]
    conn.execute("UPDATE resources SET answer_count=? WHERE id=?", (n, r))
conn.commit()
chg = [(r, before[r], conn.execute("SELECT answer_count FROM resources WHERE id=?", (r,)).fetchone()[0])
       for r in rids if before[r] != conn.execute("SELECT answer_count FROM resources WHERE id=?",
                                                  (r,)).fetchone()[0]]
print("备份", os.path.basename(bp), "| 卷", len(rids), "| 计数变化", len(chg))
for r in chg[:8]:
    print("  卷%s %s → %s" % r)
