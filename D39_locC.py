# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
TARGET=[(1858333,732074,['能确定具体位置']),(1881902,733079,['命题中，正确']),
 (1857021,732020,['不等式的个数']),(1860381,732182,['代入消元法']),
 (1947090,737665,['成立的条件'])]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid,rid,feats in TARGET:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r['path'])
    print('#%s rid%s 页数%d'%(qid,rid,len(d)))
    for i,p in enumerate(d):
        t=p.get_text()
        if '解析版' in t and any(f in t for f in feats):
            for ln in [x.strip() for x in t.splitlines() if x.strip()]:
                if any(f in ln for f in feats) and re.match(r'^\d',ln): print('  解析p%d: %s'%(i+1,ln[:36]))
    d.close()
con.close()
