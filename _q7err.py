# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

IDS = [2152498, 2107975, 2131804, 1865152, 2257041, 2147245, 1784843]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        r = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.ext,r.path,r.subject,r.grade "
                      "from questions q join resources r on r.id=q.resource_id where q.id=?", [qid]).fetchone()
        if not r:
            print('#%d 不存在' % qid)
            continue
        print('=' * 100)
        print('#%d rid%d seq%s qtype=%s pk=%s | %s | %s/%s | %s' % (r[0], r[1], r[2], r[3], r[9], r[10], r[13], r[14], r[11]))
        print('path:', r[12])
        print('--- 题干[%d] ---' % len(r[4] or ''))
        print((r[4] or '').replace(chr(10), '\n'))
        print('--- 选项 ---', r[5])
        print('--- 答案 ---', r[6])
        print('--- 解析[%d] ---' % len(r[7] or ''))
        print((r[7] or '').replace(chr(10), '\n'))
        print('--- images ---', r[8])
        print()
