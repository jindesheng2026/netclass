# -*- coding: utf-8 -*-
import sys, os, json, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
RID = 731845
rows = json.load(open(r"E:\jin\netclass\data\backup\卷731845_闸门测试前.json", encoding="utf-8"))
keep = [x['id'] for x in rows]
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = ",".join("?" * len(keep))
n = conn.execute("DELETE FROM questions WHERE resource_id=? AND id NOT IN (%s)" % q, [RID] + keep).rowcount
conn.execute("UPDATE resources SET parse_status='noanswer', question_count=?, answer_count=? WHERE id=?",
             (len(keep), sum(1 for x in rows if x['has_answer']), RID))
conn.commit()
print("清理本轮多写的题:", n)
print("现存题:", conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (RID,)).fetchone()[0], "/ 备份", len(keep))
print("总题数:", conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0], " 可抽:", conn.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
