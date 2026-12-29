# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=731722').fetchone()
d=fitz.open(r['path'])
# 学生版 p1-17 题干行(含题号．或 下列/已知/若)
print('=== 学生版题干行 ===')
for i in range(0,17):
    for ln in [x.strip() for x in d[i].get_text().splitlines() if x.strip()]:
        if re.match(r'^\d{1,2}[．.]',ln) and any(k in ln for k in ['下列','已知','若','方程','等式','下列各式','关于','运用']):
            print('p%d'%(i+1),ln[:44])
d.close(); con.close()
