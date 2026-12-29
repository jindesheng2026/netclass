# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
import ans_guard

ids = [int(x) for x in sys.argv[1:]]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for i in ids:
        r = c.execute('SELECT id,resource_id,qtype,stem,answer FROM questions WHERE id=?', (i,)).fetchone()
        if not r:
            print(i, '无'); continue
        print('#%d 卷%d [%s] 答案=%s' % (r['id'], r['resource_id'], r['qtype'], repr(r['answer'])))
        print('   ' + (r['stem'] or '')[:220].replace('\n', ' / '))
        print('   判：%s' % ans_guard.judge({'qtype': r['qtype'], 'stem': r['stem'], 'answer': r['answer']}))
