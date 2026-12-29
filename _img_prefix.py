# -*- coding: utf-8 -*-
import sys, re, sqlite3, collections
sys.path.insert(0, r'E:\jin\netclass')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
P = re.compile(u'【(IMG[^:】：]{0,4})[:：]')
c = collections.Counter()
n = 0
cur = conn.execute("select stem from questions where stem like '%【IMG%'")
while True:
    rows = cur.fetchmany(30000)
    if not rows: break
    for (s,) in rows:
        for m in P.finditer(s or ''):
            c[m.group(1)] += 1
            n += 1
print('总标记', n)
for k, v in c.most_common(20):
    print(repr(k), v)
