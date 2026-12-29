# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (1592533,1592589):
    r=db.execute("SELECT id,resource_id,qtype,sub,stem,options,answer,analysis,images,has_answer,pickable,txt_reason FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{r[0]} rid={r[1]} qtype={r[2]} sub={r[3]} ha={r[9]} pick={r[10]}")
    print("STEM:",r[4])
    print("OPTS:",r[5])
    print("ANS:",r[6])
    print("ANA:",r[7])
    print("IMAGES:",r[8])
# 护栏
EX={1203066,1202862,1048129,143400,807060}
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
a={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
for q in (1592533,1592589):
    print(q,'guard',q in g,q in a,q in m,q in EX)
db.close()
