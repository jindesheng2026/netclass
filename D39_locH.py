# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
JOBS=[(1951844,737901,['聪聪','数对']),(1964791,738455,['平移','顶点']),
 (1952840,737919,['向右平移','对称点']),(1950379,737860,['直线','经过点']),
 (1950388,737860,['方程','一次函数']),(1946895,737672,['相交于点','方程']),
 (1947138,737681,['错误的解法']),(1947139,737681,['较为简单的方法'])]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for qid,rid,feats in JOBS:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r[0])
    hits=[]
    for i,p in enumerate(d):
        t=p.get_text()
        if '解析版' in t and any(f in t for f in feats):
            for ln in [x.strip() for x in t.splitlines() if x.strip()]:
                if any(f in ln for f in feats) and re.match(r'^\d',ln): hits.append((i+1,ln[:40]))
    print('#%s rid%s'%(qid,rid))
    for h in hits[:4]: print('   p%d %s'%h)
    if not hits: print('   (无题号命中)')
    d.close()
con.close()
