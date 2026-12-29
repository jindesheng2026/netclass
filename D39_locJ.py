# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
for rid,feats in [(737919,['A(-1,2)','(-1, 2)','关于 x 轴','关于x轴']),
                  (738455,['1,-2','(-1,3)','内部任意一点','D 坐标'])]:
    con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone(); con.close()
    d=fitz.open(r[0]); print('='*60,'rid',rid)
    for i,p in enumerate(d):
        t=p.get_text()
        tag='解析' if '解析版' in t else '学生'
        if any(f.replace(' ','') in t.replace(' ','') for f in feats):
            print('  p%d[%s]'%(i+1,tag),[f for f in feats if f.replace(' ','') in t.replace(' ','')])
            for ln in [x.strip() for x in t.splitlines() if x.strip()]:
                if re.match(r'^\d',ln) and any(c in ln for c in ('平移','对称','顶点','对应点')):
                    print('     ',ln[:42])
    d.close()
