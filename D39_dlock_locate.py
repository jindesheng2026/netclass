# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
targets={740915:['x','±7'],740988:['相反数','±5'],741051:['x','xy'],743247:['m','m-n']}
for rid,kws in targets.items():
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    if not r: print(rid,'无卷'); continue
    p=r['path']; print('='*60); print('rid',rid,p[-50:])
    if not os.path.exists(p): print('  路径不可读'); continue
    doc=fitz.open(p)
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if ('±7' in t and 'x' in t) or ('±5' in t and '相反数' in t) or ('±1' in t and ('xy' in t or 'x-y' in t)) or ('-2' in t and 'm-n' in t):
            print('  p%d 命中: %s'%(i+1, re.sub(r'\s+',' ',t)[:80]))
    doc.close()
con.close()
