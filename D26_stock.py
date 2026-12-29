# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, json, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer,images,images FROM questions WHERE txt_reason LIKE '%破图%' ORDER BY id""").fetchall()
print("命中",len(rows))
print("题型",collections.Counter(r[2] for r in rows))
print("ha",collections.Counter(r[7] for r in rows))
def imglist(s):
    try:
        v=json.loads(s); return v if isinstance(v,list) else []
    except Exception: return [x for x in re.split(r'[\s,]+',s) if x]
for r in rows[:12]:
    il=imglist(r[8])
    print("="*70)
    print(f"#{r[0]} rid={r[1]} {r[2]} ans={r[5]!r} imgs={len(il)}")
    print(" STEM:",(r[3] or '')[:80].replace('\n','|'))
    print(" IMGS:",il)
db.close()
