# -*- coding: utf-8 -*-
import sqlite3, os, sys, io, time, re
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
APPLY="--apply" in sys.argv; QID=2126625
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
q=con.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
g=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(QID,)).fetchone()[0]
a=con.execute("SELECT count(*) FROM answers WHERE question_id=?",(QID,)).fetchone()[0]
print('在池',q['pickable'],'golden',g,'answers绑定',a,'旧答',repr(q['answer']),'旧析空',not q['analysis'])
if q['pickable']!=1 or g or a:
    print('中止：护栏不符'); con.close(); sys.exit(1)
if not APPLY:
    print('DRY：拟补答案 ③⑤'); con.close(); sys.exit(0)
now=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
 qid INTEGER,rid INTEGER,act TEXT,field TEXT,old_val TEXT,at TEXT)""")
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"ans_backfill","answer",q['answer'] or "",now))
con.execute("UPDATE questions SET answer=? WHERE id=?",("③⑤",QID))
con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
            (QID,q['resource_id'],"OUTFIX","d486_ans_fill","同题副本回蓝本补答案③⑤；解析另案",2,now))
con.commit()
chk=con.execute("SELECT answer FROM questions WHERE id=?",(QID,)).fetchone()
print('已写库；新答',repr(chk['answer']))
con.close()
