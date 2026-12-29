# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    bs=c.execute('select id,stem,analysis from _page_bak3').fetchall()
    now={r[0]:r[1] for r in c.execute('select id,stem from questions where id in (select id from _page_bak3)').fetchall()}
print('备份',len(bs))
random.seed(77)
for r in random.sample(bs,8):
    qid,st,an=r[0],r[1] or '',r[2] or ''
    n=now.get(qid,'')
    if st!=n:
        print('--qid=%s 题干前:%s'%(qid,repr(st[-56:])))
        print('        后:%s'%repr(n[-56:]))
    elif an:
        print('--qid=%s 仅解析变化 前:%s'%(qid,repr(an[-56:])))
print()
print('1937535 题干:',repr((c.execute('select stem from questions where id=1937535').fetchone() or [''])[0][-50:]))
print('1745367 题干尾:',repr((c.execute('select stem from questions where id=1745367').fetchone() or [''])[0][-40:]))
