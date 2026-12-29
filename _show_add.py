# -*- coding: utf-8 -*-
import sys, re, difflib
sys.path.insert(0, r'E:\jin\netclass')
sys.argv=['x']
exec(open(r'E:\jin\netclass\_absorb_prune.py',encoding='utf-8').read().split('def main')[0])
import db
with db.db() as c:
    rows=[dict(x) for x in c.execute('select b.qid,b.rid,b.stem o,q.stem n from _absorb_bak b join questions q on q.id=b.qid').fetchall()]
for r in rows:
    w=bad(r['o'],r['n'])
    if not w: continue
    a=(r['o'] or '').split('\n'); b=(r['n'] or '').split('\n')
    sm=difflib.SequenceMatcher(None,a,b)
    adds=[b[j1:j2] for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag in ('insert','replace')]
    print('\nrid=%s qid=%s %s' % (r['rid'],r['qid'],','.join(w)))
    for seg in adds[:3]:
        print('  +', ' | '.join(x[:60] for x in seg)[:220])
