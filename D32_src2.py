# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in [735416,735756]:
    r=db.execute("SELECT path,name FROM resources WHERE id=?",(rid,)).fetchone()
    print('='*50,'rid',rid,r['name'])
    lines,imgs=textkit.extract_docx(r['path'])
    for i,ln in enumerate(lines):
        if '常州' in ln or '东营' in ln or 'kb' in ln.lower() or 'k ＜' in ln or 'k＜' in ln:
            for j in range(max(0,i-1),min(len(lines),i+3)):
                print(j,'|',lines[j])
            print('-'*30)
db.close()
