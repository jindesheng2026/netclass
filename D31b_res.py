# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rids=[735408,735459,735430,739179,739169,739168,16435,735427,735467,735504,739100,734091,16302,16433,26190,732018,733992,735450,738060,739092,739187,740146]
for rid in rids:
    r=db.execute("SELECT id,name,path,ext,quality,question_count,answer_count FROM resources WHERE id=?",(rid,)).fetchone()
    if r: print(rid,'|',r['ext'],'| q',r['question_count'],'a',r['answer_count'],'|',(r['name'] or '')[:36],'|',(r['path'] or '')[:75])
    else: print(rid,'NOT FOUND')
db.close()
