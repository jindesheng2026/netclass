# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, json, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
TARGET=[1961193,1946858,1881683,1879452,1914481]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in TARGET:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    r=con.execute('SELECT path FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
    print('='*70)
    print('#%s rid%s seq=%s 库答=%s'%(qid,q['resource_id'],q['seq'],repr(q['answer'])))
    print('STEM:',q['stem'][:70])
    print('OPTS:',json.loads(q['options']) if q['options'] else [])
    doc=fitz.open(r['path']); full=''
    for p in doc: full+=p.get_text()+'\n'
    doc.close()
    # 找题干特征句所在块
    feat=[t for t in re.findall(r'[\u4e00-\u9fa5]{4,}',q['stem']) if t not in ('下列','如图','正确的是','说法正确')]
    print('FEAT:',feat[:3])
con.close()
