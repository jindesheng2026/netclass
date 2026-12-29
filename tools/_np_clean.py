# -*- coding: utf-8 -*-
"""清理答题卡卷残题（49 卷 72 题，全部无答案，因答题区格式文字被误当题）"""
import sqlite3, sys, json, time, os, shutil
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\backup"
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
qids = [r[0] for r in c.execute("SELECT q.id FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper'")]
print("待删:", len(qids))
qs = ",".join("?" * len(qids))
rows = [dict(r) for r in c.execute("SELECT * FROM questions WHERE id IN (%s)" % qs, qids)]
fp = [dict(r) for r in c.execute("SELECT * FROM question_fp WHERE qid IN (%s)" % qs, qids)]
res_before = [dict(r) for r in c.execute("SELECT id,name,question_count,answer_count FROM resources WHERE parse_status='notpaper'")]
stamp = time.strftime("%Y%m%d_%H%M%S")
p = os.path.join(BAK, "notpaper_残题备份_%s.json" % stamp)
json.dump({"questions": rows, "question_fp": fp, "resources": res_before}, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份:", p)

c.execute("DELETE FROM question_fp WHERE qid IN (%s)" % qs, qids)
c.execute("DELETE FROM questions WHERE id IN (%s)" % qs, qids)
left = c.execute("SELECT COUNT(q.id) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper'").fetchone()[0]
print("删除后 notpaper 残题:", left)
c.execute("UPDATE resources SET question_count=0, answer_count=0 WHERE parse_status='notpaper'")
print("卷计数已清零")
c.commit()
print("questions 总数:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
