# -*- coding: utf-8 -*-
r"""stage6_solve.py —— 剩余「题干是解答开头」86 题"""
import sqlite3, re

DB = r'E:\jin\netclass\data\app.db'
RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
c = sqlite3.connect(DB)
BLOCKED = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
n = 0
for qid, rid, seq, qt, stem, ans, ana in c.execute(
        "select id, resource_id, seq, qtype, stem, answer, analysis from questions where pickable=1"):
    if rid in BLOCKED or not stem or not RE_SOLVE.match(stem):
        continue
    n += 1
    if n <= 20:
        print('#%d 卷%d seq%d %s | %s' % (qid, rid, seq, qt, stem[:110].replace('\n', ' ')))
print('共 %d 题' % n)
c.close()
