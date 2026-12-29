# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
ids=[r[0] for r in db.execute("SELECT id FROM questions WHERE txt_reason LIKE '%破图%'")]
gold={r[0] for r in db.execute("SELECT qid FROM golden_truth")}
ans={r[0] for r in db.execute("SELECT DISTINCT question_id FROM answers")}
man={r[0] for r in db.execute("SELECT qid FROM manual_block")}
EX={1203066,1202862,1048129,143400,807060}
g=[i for i in ids if i in gold]; a=[i for i in ids if i in ans]; m=[i for i in ids if i in man]
print("总数",len(ids),"golden",len(g),g,"answers",len(a),a,"manual",len(m),m[:10])
print("豁免命中",[i for i in ids if i in EX])
db.close()
