# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MISS=[2264720,2264725,2264745,2264759,2264783,2264784,2264803,2264805,2264806,2264811,2264846,2264848,2268616,2268841,2269003,2269156]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in MISS:
    r=db.execute("SELECT stem,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem=r['stem'].split('【答案】')[0].strip()
    ana=(r['analysis'] or '').strip()
    print('='*55); print(f"#{q}")
    print('STEM首:',stem[:70].replace(chr(10),' '))
    print('ANA首 :',ana[:70].replace(chr(10),' '))
db.close()
