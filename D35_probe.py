# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
pool=db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
print('在池',pool,'护栏',len(gold),len(answ),len(mb))
# 字段样本
q=db.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,images FROM questions WHERE pickable=1 AND options IS NOT NULL AND options!='' LIMIT 1").fetchone()
print('样本 opt=',repr(q['options'])[:200])
print('样本 img=',repr(q['images'])[:200])
db.close()
