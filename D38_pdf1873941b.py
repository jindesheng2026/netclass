# -*- coding: utf-8 -*-
import fitz, os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
p=con.execute('select path from questions q left join resources rs on rs.id=q.resource_id where q.id=1873941').fetchone()['path']; con.close()
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if '分解因式' in t or '因式分解' in t:
        # 找含 x²+9 / 36 / 平方差 的行
        for line in t.splitlines():
            if re.search(r'x.{0,3}9|36|平方差|完全平方|方程组|8x|9y|5y',line):
                print(i,'|',line.strip()[:80])
