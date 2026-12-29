# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for rid,qid in [(738278,1960524),(738283,None)]:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r['path'])
    print('='*20,'rid%s 页数%d'%(rid,len(d)))
    # 学生版找题干关键词
    for i in range(len(d)):
        t=d[i].get_text()
        if ('变形' in t or '整式的乘法' in t or '因式分解' in t) and i<8:
            for ln in [x.strip() for x in t.splitlines() if x.strip()]:
                if re.match(r'^\d{1,2}[．.]',ln) or '甲' in ln or '乙' in ln:
                    print('  学生p%d'%(i+1),ln[:46])
    d.close()
if qid:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    print('\n#%s ans=%s'%(qid,repr(q['answer'])))
    print('stem:',q['stem'])
    print('opts:',json.loads(q['options']))
con.close()
