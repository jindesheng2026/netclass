import sqlite3, random
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
print('--- points 非空样例 ---')
for r in c.execute("select q.points, substr(q.stem,1,40) s from questions q join resources r on r.id=q.resource_id where r.grade='七年级' and r.subject='数学' and q.points<>'' limit 12"):
    print('  [%s] %s' % ((r['points'] or '')[:60], r['s'].replace(chr(10),' ')))
print('--- 含「整式」相关 points 高频词 ---')
import collections
cnt = collections.Counter()
for r in c.execute("select points from questions q join resources r on r.id=q.resource_id where r.grade='七年级' and r.subject='数学' and q.points<>''"):
    for w in ['整式','幂','乘方','乘法公式','平方差','完全平方','同底数']:
        if w in (r['points'] or ''): cnt[w]+=1
print(dict(cnt))
print('--- 总数 ---')
print(c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.grade='七年级' and r.subject='数学'").fetchone()[0])
