# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
# 737672 p11
r=con.execute('SELECT path FROM resources WHERE id=?',(737672,)).fetchone()
d=fitz.open(r[0]); pix=d[10].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
out=os.path.join(OUT,'c737672_p11.png'); pix.save(out); print(out); d.close()
# 737860 找 #1950388 指纹
r=con.execute('SELECT path FROM resources WHERE id=?',(737860,)).fetchone()
d=fitz.open(r[0])
for i,p in enumerate(d):
    t=p.get_text()
    if ('mx+n' in t and 'x-1' in t) or ('交点坐标' in t and 'mx' in t):
        tag='解析' if '解析版' in t else '学生'
        print('  737860 p%d[%s] 命中'%(i+1,tag))
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if 'mx' in ln or '交点' in ln: print('    ',ln[:44])
d.close(); con.close()
