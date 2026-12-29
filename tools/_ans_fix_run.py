# -*- coding: utf-8 -*-
"""回滚确认错配的答案（宁缺勿错）：
   9762 整卷 17 条（答案段与题序整体错位）
   9328 第 11 题
   9655 第 30 题（原文单选 C，库内 CA）
"""
import sqlite3, sys, json, time, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row

plan = {9762: "all", 9328: [11], 9655: [30]}
bak = {}
for rid, what in plan.items():
    sql = "SELECT id,seq,answer,analysis,has_answer FROM questions WHERE resource_id=?"
    args = [rid]
    if what != "all":
        sql += " AND seq IN (%s)" % ",".join("?" * len(what))
        args += what
    rows = [dict(r) for r in c.execute(sql, args)]
    bak[str(rid)] = rows
    print(rid, "回滚", len(rows), "条")

p = r"E:\jin\netclass\data\backup\错配答案回滚_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份", p)

for rid, what in plan.items():
    sql = "UPDATE questions SET answer='', analysis='', has_answer=0 WHERE resource_id=?"
    args = [rid]
    if what != "all":
        sql += " AND seq IN (%s)" % ",".join("?" * len(what))
        args += what
    n = c.execute(sql, args).rowcount
    left = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
    tot = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (rid,)).fetchone()[0]
    st = "parsed" if left else "noanswer"
    c.execute("UPDATE resources SET answer_count=?, parse_status=? WHERE id=?", (left, st, rid))
    print("卷%d 清空 %d 条；现答案 %d/%d 题，状态 %s" % (rid, n, left, tot, st))
c.commit()
print("全库有答案题:", c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1").fetchone()[0])
