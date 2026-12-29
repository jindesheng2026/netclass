# -*- coding: utf-8 -*-
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
q = lambda s: c.execute(s).fetchone()[0]
print('A. path 含 初中\\七年级\\数学 :', q(r"select count(*) from resources where path like '%初中\七年级\数学%'"))
print('B. subject=数学 且 path 含 七年级 :', q("select count(*) from resources where subject='数学' and path like '%七年级%'"))
print('C. subject=数学 且 path 含 初一/7年级/七年级(上|下) :', q("select count(*) from resources where subject='数学' and (path like '%初一%' or path like '%7年级%' or path like '%七年级%')"))
print()
print('B 的前缀分布（前 4 级目录）:')
import collections
cnt = collections.Counter()
for (p,) in c.execute("select path from resources where subject='数学' and path like '%七年级%'"):
    parts = p.split('\\')
    cnt['\\'.join(parts[3:6])] += 1
for k, v in cnt.most_common(18):
    print('  %-52s %d' % (k, v))
print()
print('A 口径题数与答案数:')
print('  卷', q(r"select count(*) from resources where path like '%初中\七年级\数学%'"))
print('  题', q(r"select count(*) from questions q join resources r on r.id=q.resource_id where r.path like '%初中\七年级\数学%'"))
print('  有答案', q(r"select count(*) from questions q join resources r on r.id=q.resource_id where r.path like '%初中\七年级\数学%' and q.has_answer=1"))
print('A 口径路径样例:')
for (p,) in c.execute(r"select path from resources where path like '%初中\七年级\数学%' limit 4"):
    print('   ', p)
