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
db.close()
