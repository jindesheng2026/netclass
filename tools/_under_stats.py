# -*- coding: utf-8 -*-
"""导出本轮重解卷 rid 名单 + 全库现状"""
import csv, json, sqlite3
rows = [r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\欠切_汇总.csv", encoding="utf-8-sig"))
        if r["verdict"] == "reparse_ok"]
ids = sorted(int(r["rid"]) for r in rows)
json.dump(ids, open(r"E:\jin\netclass\data\export\重解_rids.json", "w", encoding="utf-8"))
print("重解名单", len(ids))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("题总数", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("带答案", c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1").fetchone()[0])
print("可抽带答", c.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.has_answer=1 AND q.pickable=1 AND r.dup_of IS NULL AND r.parse_status!='notpaper'""").fetchone()[0])
print("状态", c.execute("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("6192", c.execute("SELECT question_count,answer_count FROM resources WHERE id=6192").fetchone())
