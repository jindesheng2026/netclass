# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
# 738455 全卷题号扫描
r=con.execute('SELECT path FROM resources WHERE id=?',(738455,)).fetchone()
d=fitz.open(r[0])
for i,p in enumerate(d):
    t=p.get_text(); tag='解析' if '解析版' in t else '学生'
    if '-1' in t and ('平移' in t or '对应点' in t or '内部' in t):
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if re.match(r'^\d',ln) and ('平移' in ln or '对应点' in ln or '内部' in ln):
                print('738455 p%d[%s] %s'%(i+1,tag,ln[:44]))
d.close()
# 737919 渲染
r=con.execute('SELECT path FROM resources WHERE id=?',(737919,)).fetchone()
d=fitz.open(r[0])
for pg in (1,2,27):
    pix=d[pg-1].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
    out=os.path.join(OUT,f'c737919_p{pg}.png'); pix.save(out); print(out)
d.close(); con.close()
