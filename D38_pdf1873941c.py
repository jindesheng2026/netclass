# -*- coding: utf-8 -*-
import fitz, os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
p=con.execute('select path from questions q left join resources rs on rs.id=q.resource_id where q.id=1873941').fetchone()['path']; con.close()
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if '23．' in t and ('方程组' in t or '8x' in t or '9y' in t):
        print('='*30,'page',i)
        # 打印23题起的段
        idx=t.find('23．')
        print(t[idx:idx+700])
