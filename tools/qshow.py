# -*- coding: utf-8 -*-
r"""qshow.py —— 看单题现状"""
import sqlite3, sys
DB = r'E:\jin\netclass\data\app.db'
qid = int(sys.argv[1])
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
r = c.execute("""select q.*, r.name rname, r.path rpath, r.ext rext, r.question_count rqn
                 from questions q join resources r on r.id=q.resource_id where q.id=?""", (qid,)).fetchone()
if not r:
    print('无此题'); sys.exit()
for k in ('id', 'resource_id', 'seq', 'qtype', 'points', 'difficulty', 'score',
          'has_answer', 'opts_bad', 'cond_bad', 'cond_reason', 'pickable', 'kp'):
    print('%-12s %s' % (k, r[k]))
print('--- 卷:', r['resource_id'], r['rname'], '|', r['rpath'], '| 题数', r['rqn'])
print('--- stem (%d 字) ---' % len(r['stem'] or ''))
print(r['stem'])
print('--- options ---')
print(r['options'])
print('--- answer ---')
print(r['answer'])
print('--- analysis ---')
print((r['analysis'] or '')[:1200])
print('--- images ---')
print(r['images'])
c.close()
