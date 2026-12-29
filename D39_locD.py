# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
for rid,kw in [(732020,['不等式','个数']),(737665,['成立的条件','二次根式'])]:
    con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone(); con.close()
    d=fitz.open(r[0])
    print('='*60,'rid',rid,'页数',len(d))
    for i,p in enumerate(d):
        t=p.get_text()
        if '解析版' in t:
            for ln in [x.strip() for x in t.splitlines() if x.strip()]:
                if any(k in ln for k in kw) and re.match(r'^\d',ln):
                    print('  p%d: %s'%(i+1,ln[:46]))
    d.close()
