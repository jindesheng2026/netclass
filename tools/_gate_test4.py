# -*- coding: utf-8 -*-
import sys, os, json, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db, ingest

RID = 731845
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db"); conn.row_factory = sqlite3.Row
rows = [dict(x) for x in conn.execute("SELECT * FROM questions WHERE resource_id=? ORDER BY seq", (RID,))]
json.dump(rows, open(r"E:\jin\netclass\data\backup\卷731845_闸门测试前.json", "w", encoding="utf-8"), ensure_ascii=False)
print("备份", len(rows), "题")
conn.execute("UPDATE resources SET parse_status='pending' WHERE id=?", (RID,)); conn.commit(); conn.close()

r = ingest.parse_one(RID)
print("parse_one:", r)
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db"); conn.row_factory = sqlite3.Row
rr = conn.execute("SELECT parse_status,question_count,answer_count,parse_msg FROM resources WHERE id=?", (RID,)).fetchone()
print("入库后: status=%s 题=%s | %s" % (rr['parse_status'], rr['question_count'], rr['parse_msg']))
print("questions 实际:", conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (RID,)).fetchone()[0])

# 恢复
for x in rows:
    conn.execute("""INSERT INTO questions(id,resource_id,seq,src_seq,qtype,stem,options,answer,analysis,points,score,difficulty,images,has_answer,opts_bad,cond_bad,cond_reason,pickable,kp,txt_bad,txt_reason,sub)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                 (x['id'],x['resource_id'],x['seq'],x.get('src_seq'),x['qtype'],x['stem'],x['options'],x['answer'],x['analysis'],
                  x['points'],x['score'],x['difficulty'],x['images'],x['has_answer'],x.get('opts_bad'),x.get('cond_bad'),
                  x.get('cond_reason'),x['pickable'],x.get('kp'),x.get('txt_bad'),x.get('txt_reason'),x.get('sub')))
conn.execute("UPDATE resources SET parse_status='noanswer', question_count=?, answer_count=? WHERE id=?", (len(rows), sum(1 for x in rows if x['has_answer']), RID))
conn.commit()
print("已恢复:", conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (RID,)).fetchone()[0], "题")
