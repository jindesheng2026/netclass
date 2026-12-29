# -*- coding: utf-8 -*-
import sys, re, difflib
sys.path.insert(0, r'E:\jin\netclass')
import db
LET=re.compile(u'[A-Za-z]')
OP=re.compile(u'[-+*/=<>\\u00d7\\u00f7\\u00b1\\u221a\\u2260\\u2264\\u2265]')
with db.db() as c:
    rows=[dict(x) for x in c.execute('select b.qid,b.rid,b.stem o,q.stem n from _absorb_bak b join questions q on q.id=b.qid').fetchall()]
hit=[]
for r in rows:
    a=(r['o'] or '').split('\n'); b=(r['n'] or '').split('\n')
    if a==b: continue
    adds=[b[j1:j2] for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b).get_opcodes() if tag=='insert']
    for seg in adds:
        for line in seg:
            if LET.search(line) and not OP.search(line) and len(line.strip())<=12:
                hit.append((r,line)); break
print('命中', len(hit))
for r,l in hit[:20]:
    print('\nrid=%s qid=%s + [%s]' % (r['rid'],r['qid'],l.strip()[:60]))
    print('  旧:', (r['o'] or '')[:80].replace('\n',' / '))
