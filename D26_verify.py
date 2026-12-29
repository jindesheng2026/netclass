# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
total=db.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
bad=db.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0]
pool=db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
gold=db.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0]
ans=db.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0]
man=db.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]
print(f"total {total} / txt_bad {bad} / pool {pool}")
print(f"护栏 golden {gold} / answers去重 {ans} / manual {man}")
# 本桶在池状态
n=db.execute("SELECT COUNT(*) FROM questions WHERE txt_reason LIKE '%破图%'").fetchone()[0]
pk=db.execute("SELECT COUNT(*) FROM questions WHERE txt_reason LIKE '%破图%' AND pickable=1").fetchone()[0]
print("本桶",n,"在池pickable",pk)
db.close()
