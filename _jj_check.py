# -*- coding: utf-8 -*-
import sys, random
sys.path.insert(0,r'E:\jin\netclass')
import db, stemjunk
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute('select q.id,q.resource_id,q.seq,q.stem,q.pickable from questions q join _stem_junk_bak b on b.qid=q.id').fetchall()
print('受清理题',len(rows))
random.seed(101)
bad=0
for r in random.sample(rows,12):
    s=r[3] or ''
    if stemjunk.strip(s)!=s: bad+=1
    print('\nrid=%s seq=%s pk=%s' % (r[1],r[2],r[4]))
    print('  现:', s.replace('\n',' / ')[-96:])
print('\n再扫仍命中', bad)
