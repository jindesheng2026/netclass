# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, pymupdf
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (643863,646376,647368,648118,653950,761698):
    r=db.execute("SELECT resource_id,answer FROM questions WHERE id=?",(q,)).fetchone()
    p=db.execute("SELECT path FROM resources WHERE id=?",(r[0],)).fetchone()[0]
    doc=pymupdf.open(p)
    full="\n".join(pg.get_text() for pg in doc)
    ans=re.findall(r'【答案】\s*([ABCD])',full)
    print(f"#{q} 库内={r[1]} 正本答案序列={ans[:25]}")
    doc.close()
db.close()
