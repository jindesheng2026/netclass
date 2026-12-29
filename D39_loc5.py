# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
TARGET={1961193:['平移'],1946858:['三元一次方程'],1881683:['二元一次方程组的有'],
 1879452:['不等式的个数'],1914481:['抛物线']}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid,feats in TARGET.items():
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    r=con.execute('SELECT path FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
    doc=fitz.open(r['path'])
    print('#%s rid%s 页数%d'%(qid,q['resource_id'],len(doc)))
    for i,p in enumerate(doc):
        t=p.get_text()
        if '解析版' in t and any(f in t for f in feats):
            # 找题号行
            for ln in [x.strip() for x in t.splitlines() if x.strip()]:
                if any(f in ln for f in feats): print('  解析p%d: %s'%(i+1,ln[:40]))
    doc.close()
con.close()
