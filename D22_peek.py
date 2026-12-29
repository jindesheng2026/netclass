# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,answer,analysis,has_answer FROM questions WHERE txt_reason LIKE '%答案字段是解析%' ORDER BY id""").fetchall()
FIG=re.compile(r'解[:：]?\s*如图所示?[：:．。\s]*$')
n=0
for r in rows:
    ans=(r[4] or '').strip()
    if FIG.match(ans): continue
    n+=1
    if n<=24:
        print("="*70)
        print(f"#{r[0]} rid={r[1]} qtype={r[2]} ha={r[6]}")
        print(" STEM:",r[3])
        print(" ANS:",repr(r[4]))
        print(" ANA:",(r[5] or '')[:150].replace('\n','|'))
db.close()
