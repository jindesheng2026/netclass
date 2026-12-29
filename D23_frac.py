# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE txt_reason LIKE '%B06%' ORDER BY id""").fetchall()
BAD=re.compile(r'[æçèøÅ]')
n=0
for r in rows:
    blob='\n'.join((r[3] or '',r[4] or '',r[5] or '',r[6] or ''))
    if BAD.search(blob):
        n+=1
        if n<=18:
            print("="*70)
            print(f"#{r[0]} rid={r[1]} {r[2]} ans={r[5]!r}")
            print(" STEM:",(r[3] or '')[:130].replace('\n','|'))
            print(" ANA:",(r[6] or '')[:100].replace('\n','|'))
print("含 æçèøÅ",n)
db.close()
