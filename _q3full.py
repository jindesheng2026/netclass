# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
import db

ids = [2122268, 2103216, 2108527]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in ids:
        c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images
                     from questions q where q.id=?""", (qid,))
        r = c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images
                     from questions q where q.id=?""", (qid,)).fetchone()
        print('=' * 100)
        print('#' + str(qid), 'rid', r[1], 'seq', r[2], r[3])
        print('[STEM len %d]' % len(r[4]))
        print(r[4])
        print('[OPTIONS]', r[5])
        print('[ANSWER]', r[6])
        print('[ANALYSIS len %d]' % len(r[7]))
        print(r[7])
        print('[IMAGES]', r[8])
