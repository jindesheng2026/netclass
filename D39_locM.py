# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1947138,1947139):
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*60,'#%s rid%s seq=%s ans=%s'%(qid,q['resource_id'],q['seq'],repr(q['answer'])))
    print('STEM:',q['stem'])
    print('OPTS:',json.loads(q['options']) if q['options'] else [])
    print('IMG:',q['images'])
# 定位 rid737681
r=con.execute('SELECT path FROM resources WHERE id=?',(737681,)).fetchone()
d=fitz.open(r[0])
for i,p in enumerate(d):
    t=p.get_text(); tag='解析' if '解析版' in t else '学生'
    if ('代入' in t or '加减' in t or '错误' in t or '简单' in t) and re.match(r'^\d',t or 'x'):
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if re.match(r'^\d',ln) and ('方程组' in ln or '代入' in ln or '错误' in ln):
                print('737681 p%d[%s] %s'%(i+1,tag,ln[:44]))
d.close(); con.close()
