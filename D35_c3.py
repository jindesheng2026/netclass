# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
re_ask=re.compile(r'填[“"\s]*[＞＜＝=][”"\s、，或]|[＞＜＝=][”"\s]*、[”"\s]*[＝=＜＞][”"\s]*或[”"\s]*[＞＜＝=]')
re_cmp=re.compile(r'[A-Za-z0-9\)）]\s*[＞＜＝=]\s*[0-9A-Za-z]')
ridc=Counter(); rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    if re_ask.search(s) and re_cmp.search(s) and (q['answer'] or '').strip():
        ridc[q['resource_id']]+=1; rows.append(q)
print('总数',len(rows))
for rid,n in ridc.most_common(30):
    r=db.execute("SELECT path,ext FROM resources WHERE id=?",(rid,)).fetchone()
    print('rid%s n=%d %s %s'%(rid,n,r['ext'] if r else 'NF',(r['path'][:70] if r and r['path'] else '')))
db.close()
