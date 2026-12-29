# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
sys.argv=['x']
exec(open(r'E:\jin\netclass\_absorb_prune.py',encoding='utf-8').read().split('def main')[0])
import db
with db.db() as c:
    rows=[dict(x) for x in c.execute('select b.qid,b.rid,b.stem o,q.stem n from _absorb_bak b join questions q on q.id=b.qid').fetchall()]
for r in rows:
    w=bad(r['o'],r['n'])
    if '上标减少' in w:
        print('\n[上标减少] rid=%s qid=%s' % (r['rid'],r['qid']))
        print('  旧:', (r['o'] or '')[:120].replace('\n',' / '))
        print('  新:', (r['n'] or '')[:120].replace('\n',' / '))
