# -*- coding: utf-8 -*-
r"""diag_26704.py —— 逐条查 26704 被哪个条件挡住"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import app, pick_rules

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
RID = 26704

print('=== resources 关键字段 ===')
cur = c.execute("select * from resources where id=?", (RID,))
r = cur.fetchone()
cols = [x[0] for x in cur.description]
d = dict(zip(cols, r))
for k in ('id', 'name', 'grade', 'subject', 'stage', 'category', 'edition', 'quality', 'dup_of',
          'internal_only', 'parse_status', 'question_count', 'is_calc', 'sz_set'):
    print('  %-14s %s' % (k, d.get(k)))

print('\n=== junk_where 展开 ===')
jw = app.junk_where()
print(type(jw))
for x in jw:
    print('  -', x)

print('\n=== 逐条计数 ===')
tests = [
    ('grade', "r.grade IN ('八年级')"),
    ('subject', "r.subject='数学'"),
    ('has_answer', "q.has_answer=1"),
    ('dup_of', "r.dup_of IS NULL"),
    ('stem', "q.stem NOT LIKE '（题干缺失%'"),
    ('quality', "(r.quality>=45 OR r.quality IS NULL)"),
]
for name, w in tests:
    n = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id "
                  "where q.resource_id=? and " + w, (RID,)).fetchone()[0]
    print('  %-12s %2d/22' % (name, n))

print('\n=== junk_where 单条计数 ===')
for i, w in enumerate(jw):
    n = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id "
                  "where q.resource_id=? and " + w, (RID,)).fetchone()[0]
    print('  #%d %-70s %2d/22' % (i, w[:70], n))

c.close()
