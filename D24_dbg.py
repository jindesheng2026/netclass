# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (643863,653950,647368):
    ana=db.execute("SELECT analysis FROM questions WHERE id=?",(q,)).fetchone()[0]
    print("#",q, repr(ana[-40:]))
    for m in re.finditer(r'([ABCD])\s*符合题意|故本题选\s*([ABCD])|故选\s*([ABCD])',ana):
        print("  命中",m.groups())
db.close()
