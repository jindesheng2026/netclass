# -*- coding: utf-8 -*-
import sqlite3, os, sys, io, time
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
APPLY="--apply" in sys.argv; QID=1169540
NEW_STEM=("（2019·河南宜阳·初二期末）如图，四边形ABCD 是边长为1 的正方形，"
          "△PBC 为等边三角形，求 △PBD 的面积．【IMG:g18632_p11_19.png】")
NEW_ANS="(√3−1)/4"
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
q=con.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
g=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(QID,)).fetchone()[0]
a=con.execute("SELECT count(*) FROM answers WHERE question_id=?",(QID,)).fetchone()[0]
print('在池',q['pickable'],'golden',g,'answers',a,'旧答',repr(q['answer']))
if q['pickable']!=1 or g or a:
    print('中止：护栏不符'); con.close(); sys.exit(1)
# 护栏：IMG token 在位、图落地
import re
toks=re.findall(r'【IMG:([^】]+)】',NEW_STEM)
md=os.path.join(ROOT,'data','media',str(q['resource_id']))
for t in toks:
    ok=os.path.exists(os.path.join(md,t))
    print('图',t,'落地',ok)
    if not ok: print('中止：图缺失'); con.close(); sys.exit(1)
if not APPLY:
    print('DRY：新题干',repr(NEW_STEM)); print('新答',repr(NEW_ANS)); con.close(); sys.exit(0)
now=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
 qid INTEGER,rid INTEGER,act TEXT,field TEXT,old_val TEXT,at TEXT)""")
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"stem_rebuild","stem",q['stem'] or "",now))
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"ans_backfill","answer",q['answer'] or "",now))
con.execute("UPDATE questions SET stem=?, answer=? WHERE id=?",(NEW_STEM,NEW_ANS,QID))
con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
            (QID,q['resource_id'],"OUTFIX","d486_stem_rebuild","回源重建几何题干(正方形ABCD边长1/△PBC等边/求△PBD面积)并修正答案(√3−1)/4；解析后段塌陷留档",2,now))
con.commit()
chk=con.execute("SELECT stem,answer FROM questions WHERE id=?",(QID,)).fetchone()
print('已写库；题干',repr(chk['stem']),'答',repr(chk['answer']))
con.close()
