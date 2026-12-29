# -*- coding: utf-8 -*-
import sqlite3, json
BAKF = r"E:\jin\netclass\data\backup\_wm_deep3_20261206_092759.jsonl"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
n = 0
for line in open(BAKF, encoding='utf-8'):
    d = json.loads(line)
    b = d['before']
    sets = ', '.join('%s=?' % k for k in b)
    c.execute("update questions set %s where id=?" % sets, list(b.values()) + [d['id']])
    n += 1
c.commit(); c.close()
print("已回滚 %d 题" % n)
