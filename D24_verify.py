# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
print("total",db.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("txt_bad",db.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0])
print("pool",db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("golden",db.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0])
print("answers",db.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0])
print("manual",db.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0])
# 本桶护栏
ids=[r[0] for r in db.execute("SELECT id FROM questions WHERE txt_reason LIKE '%选项空壳%'")]
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
a={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
EX={1203066,1202862,1048129,143400,807060}
hit=[(i,'g' if i in g else 'a' if i in a else 'm' if i in m else 'EX') for i in ids if i in g or i in a or i in m or i in EX]
print("本桶护栏命中",hit)
db.close()
