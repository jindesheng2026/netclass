# -*- coding: utf-8 -*-
import sqlite3, os, sys, io, time
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
APPLY="--apply" in sys.argv; QID=2203144
NEW_ANS="两；二元一次方程；公共解"
NEW_ANA=("二元一次方程组是由两个含有相同未知数的二元一次方程联立组成的；"
         "方程组的解是使方程组中两个方程都成立的未知数的值，即两个方程的公共解。")
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
q=con.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
g=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(QID,)).fetchone()[0]
a=con.execute("SELECT count(*) FROM answers WHERE question_id=?",(QID,)).fetchone()[0]
print('在池',q['pickable'],'golden',g,'answers绑定',a,'旧答',repr(q['answer']),'旧析空',not q['analysis'])
print('题干:',repr(q['stem']))
if q['pickable']!=1 or g or a:
    print('中止：护栏不符'); con.close(); sys.exit(1)
if not APPLY:
    print('DRY：拟补答案',repr(NEW_ANS),'解析',repr(NEW_ANA)); con.close(); sys.exit(0)
now=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
 qid INTEGER,rid INTEGER,act TEXT,field TEXT,old_val TEXT,at TEXT)""")
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"ans_backfill","answer",q['answer'] or "",now))
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"ana_backfill","analysis",q['analysis'] or "",now))
con.execute("UPDATE questions SET answer=?, analysis=? WHERE id=?",(NEW_ANS,NEW_ANA,QID))
con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
            (QID,q['resource_id'],"OUTFIX","d486_ans_fill","概念填空题回源补答案与定义解析",2,now))
con.commit()
chk=con.execute("SELECT answer,analysis FROM questions WHERE id=?",(QID,)).fetchone()
print('已写库；新答',repr(chk['answer']),'析空',not chk['analysis'])
con.close()
