# -*- coding: utf-8 -*-
import sqlite3, os, sys, io, time, json
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
APPLY="--apply" in sys.argv
QIDS=(1873604,2203145)
NEW_STEM=("（21-22 七年级下·河北邢台·期中）若二元一次方程组 4x−3y=13 的解为 x=1，y=−3，"
          "则下列方程中可以是（ ）．")
NEW_OPTS=["x+y=4","x−y=4","xy=3","2x+y=1"]
NEW_OPTS_JSON=json.dumps(NEW_OPTS,ensure_ascii=False)
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
for QID in QIDS:
    q=con.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
    g=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(QID,)).fetchone()[0]
    a=con.execute("SELECT count(*) FROM answers WHERE question_id=?",(QID,)).fetchone()[0]
    print('===',QID,'rid',q['resource_id'],'在池',q['pickable'],'golden',g,'answers',a,'答',repr(q['answer']))
    if q['pickable']!=1 or g or a:
        print('中止：护栏不符'); con.close(); sys.exit(1)
    if not APPLY:
        print(' DRY 题干',repr(NEW_STEM)); print(' DRY 选项',NEW_OPTS_JSON); continue
    now=time.strftime("%Y-%m-%d %H:%M:%S")
    con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
     qid INTEGER,rid INTEGER,act TEXT,field TEXT,old_val TEXT,at TEXT)""")
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"stem_rebuild","stem",q['stem'] or "",now))
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"opt_clean","options",q['options'] or "",now))
    con.execute("UPDATE questions SET stem=?, options=? WHERE id=?",(NEW_STEM,NEW_OPTS_JSON,QID))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
                (QID,q['resource_id'],"OUTFIX","d486_stem_rebuild","回源重建方程组选择题题干(4x−3y=13,解x=1,y=−3)并清D项分段残文、规范四选项",2,now))
con.commit()
for QID in QIDS:
    c=con.execute("SELECT stem,options,answer FROM questions WHERE id=?",(QID,)).fetchone()
    print('已写',QID,'题干',repr(c['stem']),'选项',c['options'],'答',repr(c['answer']))
con.close()
