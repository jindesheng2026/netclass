# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in (18248,18294):
    r=db.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    lines,imgs=textkit.extract_docx(r['path'])
    print('='*50,'rid',rid,'lines',len(lines))
    for i,ln in enumerate(lines):
        if ('2﹣2' in ln or '中位数' in ln and 'm' in ln) and ('南充' in ln or 'm' in ln):
            print(i,'|',repr(ln[:110]))
db.close()
