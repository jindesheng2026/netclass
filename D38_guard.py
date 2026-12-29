# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
guard={}
for t,col in (('golden_truth','qid'),('manual_block','qid'),('answers','question_id')):
    try: guard[t]=set(r[0] for r in con.execute('select %s from %s'%(col,t)))
    except Exception: guard[t]=set()
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D38\D38_batch1.csv',encoding='utf-8-sig')))
for r in rows:
    q=int(r['qid'])
    d=con.execute('select * from questions where id=?',(q,)).fetchone()
    g=[t for t in guard if q in guard[t]]
    stem=d['stem'] or ''; ans=d['answer'] or ''; ana=d['analysis'] or ''
    nimg=len(json.loads(d['images'] or '[]'))
    print('#%d rid%s [%s] 护栏%s 图%d 题长%d 答长%d 析长%d | %s'%(
        q,d['resource_id'],d['qtype'],g or '-',nimg,len(stem),len(ans),len(ana),r['档位']))
con.close()
