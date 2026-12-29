# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1901125,1901128):
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*60,'#%s rid%s seq=%s ans=%s'%(qid,q['resource_id'],q['seq'],repr(q['answer'])))
    print('STEM:',q['stem']); print('OPTS:',json.loads(q['options']) if q['options'] else [])
    print('IMG:',q['images']); print('ANA:',(q['analysis'] or '')[:120])
r=con.execute('SELECT path FROM resources WHERE id=?',(734800,)).fetchone()
d=fitz.open(r[0]); print('rid734800 页数',len(d))
for i,p in enumerate(d):
    t=p.get_text(); tag='解析' if '解析版' in t else '学生'
    if any(k in t for k in ['顶点坐标为','ax²','抛物线 y','交点在点','-1<']):
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if re.match(r'^\d',ln) and ('抛物线' in ln or '顶点' in ln):
                print('  p%d[%s] %s'%(i+1,tag,ln[:42]))
d.close(); con.close()
