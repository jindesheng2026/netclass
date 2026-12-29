# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

IDS = [1955499, 1784928, 2116556]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        r = c.execute("""select q.id,q.resource_id,q.seq,r.name,r.path,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images
                         from questions q join resources r on r.id=q.resource_id where q.id=?""", (qid,)).fetchone()
        if not r:
            print('#%d 不在库' % qid); continue
        print('\n' + '=' * 80)
        print('#%d rid=%s seq=%s %s | %s' % (r[0], r[1], r[2], r[3], r[4]))
        print('qtype=%s' % r[5])
        print('--- stem ---'); print(r[6])
        print('--- options ---'); print(r[7])
        print('--- answer ---'); print(r[8])
        print('--- analysis ---'); print((r[9] or '')[:1500])
        print('--- images ---'); print(r[10])
