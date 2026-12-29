# -*- coding: utf-8 -*-
"""补剥剩余 4 条 ## 前缀
python _code3_rest4b.py / --apply
"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qhash2_bak'

IDS = [1241939, 1241961, 1243163, 1243207]

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = []
    for qid in IDS:
        a = c.execute('select answer from questions where id=?', (qid,)).fetchone()[0]
        rest = (a or '').lstrip('#').strip()
        rows.append((qid, a, rest))
        print('#%d %r -> %r' % (qid, a, rest))
    if APPLY:
        for qid, a, rest in rows:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
            c.execute('update questions set answer=? where id=?', (rest, qid))
        c.commit()
        print('补剥 %d 条' % len(rows))
        print('剩余 like #:', c.execute("select count(*) from questions where pickable=1 and answer like '#%'").fetchone()[0])
        print('answer 含 # 不含前缀:', c.execute("select count(*) from questions where pickable=1 and answer like '%#%'").fetchone()[0])
        print('\n含 # 的形态抽样：')
        for r in c.execute("select id,answer from questions where pickable=1 and answer like '%#%' limit 12"):
            print('   #%s %r' % (r[0], r[1][:40]))
    else:
        print('[dry]')
