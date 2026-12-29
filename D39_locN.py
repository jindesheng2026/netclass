# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=?',(1946993,)).fetchone()
print('#1946993 rid%s seq=%s ans=%s'%(q['resource_id'],q['seq'],repr(q['answer'])))
print('STEM:',q['stem']); print('OPTS:',json.loads(q['options'])); print('IMG:',q['images'])
print('ANA:',(q['analysis'] or '')[:160])
r=con.execute('SELECT path FROM resources WHERE id=?',(737671,)).fetchone()
d=fitz.open(r[0]); print('页数',len(d))
for i,p in enumerate(d):
    t=p.get_text(); tag='解析' if '解析版' in t else '学生'
    if any(k in t for k in ['康乃馨','百合花','花店','80 元','搭配']):
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if any(k in ln for k in ['康乃馨','百合','花店','搭配','成本']):
                print('737671 p%d[%s] %s'%(i+1,tag,ln[:44]))
d.close(); con.close()
