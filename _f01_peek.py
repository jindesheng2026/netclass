# -*- coding: utf-8 -*-
"""D439 peek: 两题全字段 + 卷信息 + 同卷邻题"""
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

for qid in (1900569, 1890211):
    q = cur.execute("""select q.*, r.name rname, r.subject, r.grade, r.stage, r.path rpath
                       from questions q left join resources r on r.id=q.resource_id
                       where q.id=?""", (qid,)).fetchone()
    print('=' * 70)
    print('#%s  rid=%s seq=%s qtype=%s has_answer=%s pickable=%s txt_bad=%s' %
          (qid, q['resource_id'], q['seq'], q['qtype'], q['has_answer'], q['pickable'], q['txt_bad']))
    print('卷：%s ｜ %s %s' % (q['rname'], q['subject'], q['grade']))
    print('path：%s' % q['rpath'])
    print('--- stem ---')
    print(q['stem'])
    print('--- options ---')
    print(q['options'])
    print('--- answer ---')
    print(q['answer'])
    print('--- analysis ---')
    print((q['analysis'] or '')[:600])
    print('--- images ---')
    print(q['images'])
con.close()
