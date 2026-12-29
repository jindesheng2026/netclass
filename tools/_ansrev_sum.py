# -*- coding: utf-8 -*-
"""答案反查回填：汇总备份 + 生成明细 CSV"""
import os, json, csv, glob, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
files = sorted(glob.glob(r"data\backup\答案反查回填_*.json"))
rows = []
for p in files:
    for r in json.load(open(p, encoding="utf-8")):
        for q in r.get("pairs", []):
            rows.append([r["std"], (r["std_name"] or "").replace("\n", " ")[:70], r["ans"],
                         (r["ans_name"] or "").replace("\n", " ")[:70], q["qid"],
                         (q["ans"] or "").replace("\n", " ")[:80]])
print("备份文件", len(files), "| 写入题数", len(rows), "| 涉及试卷卷", len({r[0] for r in rows}))
print("答案卷来源", len({r[2] for r in rows}))
with open(r"data\_ansrev_backup_rows.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["试卷rid", "试卷名", "答案卷rid", "答案卷名", "题目id", "补入答案"])
    w.writerows(rows)

q = c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1").fetchone()[0]
t = c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pick = c.execute("SELECT COUNT(*) FROM questions qx JOIN resources r ON r.id=qx.resource_id "
                 "WHERE qx.has_answer=1 AND qx.pickable=1 AND r.dup_of IS NULL "
                 "AND COALESCE(r.parse_status,'')<>'notpaper'").fetchone()[0]
print("全库题", t, "带答案", q, "可抽带答", pick)
print("状态", c.execute("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("短答案(<=4字)条数", sum(1 for r in rows if len(r[5]) <= 4))
