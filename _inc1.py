# -*- coding: utf-8 -*-
import sys, json, os
sys.path.insert(0, r'E:\jin\netclass')
import app, db

QID = 2089574

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        r = c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,'
                      'q.images,q.pickable,q.has_answer,q.txt_bad,q.cond_reason,'
                      'r.name,r.subject,r.grade,r.path,r.ext,r.category,r.year,r.parse_status '
                      'from questions q join resources r on r.id=q.resource_id where q.id=?', (QID,)).fetchone()
        print('=' * 100)
        print('#%s seq=%s %s pick=%s hasans=%s rid=%s' % (r[0], r[2], r[3], r[9], r[10], r[1]))
        print('卷：', r[13])
        print('科目/年级：', r[14], r[15], '| 类别', r[18], '| 年份', r[19], '| 解析状态', r[20])
        print('路径：', r[16], '| ext', r[17])
        print('txt_bad', r[11], '| cond', (r[12] or '')[:60])
        print('\n--- stem (len=%d) ---' % len(r[4] or ''))
        print(r[4])
        print('\n--- options ---')
        print(r[5])
        print('\n--- answer ---')
        print(r[6])
        print('\n--- analysis (len=%d) ---' % len(r[7] or ''))
        print((r[7] or '')[:1500])
        print('\n--- images ---')
        print(r[8])
        for fn in (json.loads(r[8] or '[]')):
            p = os.path.join(r'E:\jin\netclass\data\media', str(r[1]), fn)
            print('   %-26s %s %s' % (fn, os.path.isfile(p), (os.path.getsize(p) // 1024) if os.path.isfile(p) else '-'))
