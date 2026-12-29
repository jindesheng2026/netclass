# -*- coding: utf-8 -*-
"""R15 第二眼：multi 集中在哪些卷、答案非字母的 27 条长什么样"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
print('=== multi 题最多的卷（看是不是多选专题）===')
for r in c.execute("""SELECT q.resource_id rid, COUNT(*) n, r.name
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.qtype='multi'
 GROUP BY q.resource_id ORDER BY n DESC LIMIT 18"""):
    print('  %5d 卷%6s %s' % (r['n'], r['rid'], (r['name'] or '')[:52]))
n1 = c.execute("""SELECT COUNT(DISTINCT resource_id) FROM questions WHERE qtype='multi'""").fetchone()[0]
print('multi 分布在 %d 卷' % n1)
print('\n=== 答案非字母 / 无答案的卷名 ===')
for r in c.execute("""SELECT q.id,q.resource_id,q.answer,r.name FROM questions q
 JOIN resources r ON r.id=q.resource_id
 WHERE q.qtype='multi' AND (q.answer IS NULL OR q.answer='' OR q.answer NOT GLOB '*[A-H]*')
 LIMIT 12"""):
    print('  q=%s rid=%s %r | %s' % (r['id'], r['resource_id'], (r['answer'] or '')[:40], (r['name'] or '')[:40]))
