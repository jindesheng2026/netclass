# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
EX={1203066,1202862,1048129,143400,807060}
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
a={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
rows=db.execute("SELECT id,has_answer FROM questions WHERE txt_reason LIKE '%答案字段是解析%'").fetchall()
guard=[(r[0],'g' if r[0] in g else 'a' if r[0] in a else 'm' if r[0] in m else 'EX') for r in rows if r[0] in EX or r[0] in g or r[0] in a or r[0] in m]
print("护栏命中",guard)
print("缺答案",[r[0] for r in rows if not r[1]])
print("total",db.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("txt_bad",db.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0])
print("pool",db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("golden",len(g),"answers",len(a),"去重",db.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0],"manual",len(m))
db.close()
