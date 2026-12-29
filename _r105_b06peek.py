# -*- coding: utf-8 -*-
import sqlite3, os, csv, re, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
p='data/export/_r105_B06分型_20261216.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
by=collections.defaultdict(list)
for r in rows: by[r['乱码族']].append(r['id'])
for fam in ['GREEK','FFFD']:
    ids=by[fam][:4]
    print('='*12,fam,len(by[fam]))
    for qid in ids:
        q=con.execute("SELECT q.id,q.seq,r.path,r.name,q.stem,q.analysis,q.answer,q.has_answer FROM questions q LEFT JOIN resources r ON q.resource_id=r.id WHERE q.id=?",(qid,)).fetchone()
        print('-'*8,qid,'seq',q['seq'],'ans',(q['answer'] or '')[:12],'has',q['has_answer'])
        print('  path:',q['path'])
        print('  stem:',(q['stem'] or '')[:160])
        print('  ana :',(q['analysis'] or '')[:120])
con.close()
