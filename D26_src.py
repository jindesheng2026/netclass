# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for rid in (741909,743092,742552,743114,741971):
    r=db.execute("SELECT id,path,name,ext,question_count,answer_count,parse_status,quality FROM resources WHERE id=?",(rid,)).fetchone()
    print(r)
db.close()
