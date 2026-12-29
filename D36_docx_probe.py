# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, zipfile
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
r=db.execute("SELECT id,name,path,ext FROM resources WHERE id=44688").fetchone()
print(r['ext'],r['path'],os.path.exists(r['path']))
p=r['path']
if p.lower().endswith('.docx'):
    z=zipfile.ZipFile(p)
    xml=z.read('word/document.xml').decode('utf-8','ignore')
    txt=re.sub(r'<[^>]+>','',xml)
    txt=re.sub(r'\s+',' ',txt)
    i=txt.find('125')
    print(txt[max(0,i-120):i+260])
db.close()
