# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
cand=[634331,636713,643863,645015,646376,647368,648118,653950,761698,1574682,1585567,1626082,1985755,632612,643797,646321]
for q in cand:
    r=db.execute("SELECT id,resource_id,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    src=db.execute("SELECT path,name FROM resources WHERE id=?",(r[1],)).fetchone()
    print(f"#{r[0]} rid={r[1]} ans={r[2]!r} imgs={r[4]}")
    print("   src:",src[1] if src else None, "|",(src[0] if src else None))
db.close()
