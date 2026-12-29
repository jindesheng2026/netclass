# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute('select id,seq,stem,pickable from questions where resource_id=735578 order by seq').fetchall()
    old={r[0]:r[2] for r in c.execute('select id,seq,stem from _exp_bak').fetchall()}
    diffs=[(r[0],r[1],old[r[0]],r[2],r[3]) for r in rows if r[0] in old and old[r[0]]!=r[2]]
    print('改动',len(diffs))
    def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
    p=r'data\export\指数上标修正_735578_20261213.csv'
    with open(p,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['qid','seq','改前题干','改后题干','pickable'])
        for d in diffs: w.writerow([d[0],d[1],clean(d[2]),clean(d[3]),d[4]])
    print('ok',len(diffs),p)
