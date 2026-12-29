# -*- coding: utf-8 -*-
import sys, re, json, random
sys.path.insert(0,r'E:\jin\netclass')
import db
rows=json.load(open(r'E:\jin\netclass\_teach2.json',encoding='utf-8'))
random.seed(11)
B=[r for r in rows if r[3]=='B']; C=[r for r in rows if r[3]=='C']; A=[r for r in rows if r[3]=='A']
print('A 组 9 条:')
for r in A: print('  ',r[0],r[1],r[2])
samp=random.sample(B,14)+random.sample(C,10)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,rid,seq,k in samp:
        st=c.execute('select stem,answer,options from questions where id=?',[qid]).fetchone()
        print('='*70); print(k,qid,'rid=%s seq=%s'%(rid,seq),'答=%r'%(st[1],),'选项=%s'%('有' if (st[2] and st[2]!='[]') else '无'))
        print(repr(st[0][:170]))
