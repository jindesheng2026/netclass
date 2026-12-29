# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
ids=(1600266,1600269,1600270,1600316,1600355,1600436,1295713)
for q in ids:
    r=db.execute("SELECT id,stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    ans=r[2]
    wrap=re.findall(r'\u3000([^\u3000]+?)\u3000',ans)
    print("="*70)
    print(f"#{r[0]} 包裹词 {len(wrap)} 个:")
    for i,w in enumerate(wrap): print(f"  [{i}] {w}")
    # 题干空数（下划线/（  ））
    blanks=len(re.findall(r'_{2,}|（\s*）|\(\s*\)',r[1]))
    print(" 题干空位约",blanks)
db.close()
