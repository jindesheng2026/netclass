# -*- coding: utf-8 -*-
"""D436 验收：基线差异卷 == 本次出池题所在卷？"""
import json
import re
import sqlite3

LOG = r"E:\jin\netclass\data\export\_d436_gold.log"
PLAN = r"E:\jin\netclass\data\export\_d436_plan.json"
txt = open(LOG, encoding='utf-8', errors='replace').read()
print(txt[:400])
m = re.findall(r'卷(\d+)', txt)
diff = set(int(x) for x in m)
plan = json.load(open(PLAN, encoding='utf-8'))
myvol = set(p['rid'] for p in plan)
print('基线差异卷 %d ｜ 本次出池题涉及卷 %d ｜ 交集 %d' % (len(diff), len(myvol), len(diff & myvol)))
extra = diff - myvol
print('差异卷中不属于本次的：%d' % len(extra))
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.execute('PRAGMA busy_timeout=900000')
for rid in sorted(extra)[:10]:
    nm = con.execute('select name from resources where id=?', (rid,)).fetchone()
    print('   rid=%s %s' % (rid, nm[0][:50] if nm else '?'))
