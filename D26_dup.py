# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, hashlib
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
pairs=[(2103966,2122604),(2123164,2123187),(2121167,2122672)]
for a,b in pairs:
    ra=db.execute("SELECT resource_id,stem,options,answer,analysis,images FROM questions WHERE id=?",(a,)).fetchone()
    rb=db.execute("SELECT resource_id,stem,options,answer,analysis,images FROM questions WHERE id=?",(b,)).fetchone()
    def h(x): return hashlib.md5(re.sub(r'\s','',x or '').encode()).hexdigest()[:8]
    print("="*60)
    print(f"#{a} rid={ra[0]}  #{b} rid={rb[0]}")
    print(" stem同",h(ra[1])==h(rb[1]),"opts同",h(ra[2])==h(rb[2]),"ans同",h(ra[3])==h(rb[3]),"ana同",h(ra[4])==h(rb[4]),"imgs同",ra[5]==rb[5])
    print(" ansA:",str(ra[3])[:50]); print(" ansB:",str(rb[3])[:50])
db.close()
