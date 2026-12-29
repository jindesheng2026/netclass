# -*- coding: utf-8 -*-
"""D440 测量：A/B 两族候选与样本"""
import importlib.util
import random
import re
import sqlite3

spec = importlib.util.spec_from_file_location('fx', r'E:\jin\netclass\_g14_fixer.py')
fx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fx)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("select id,resource_id,qtype,stem,answer,pickable from questions where qtype in ('fill','judge','solve')").fetchall()
print('扫描', len(rows))
A, B, skip = [], [], []
for r in rows:
    new, notes, ch = fx.fix(r['stem'], r['answer'], r['qtype'])
    if ch:
        (A if 'A' in ''.join(notes) else B).append((r['id'], r['qtype'], r['stem'][-70:], r['answer'], new[-70:], r['pickable']))
    elif notes:
        skip.append((r['id'], notes[0], r['stem'][-40:], r['answer'][:20]))
print('\nA 族（分数残片=答案）%d' % len(A))
for it in A[:14]:
    print('  #%s %s 尾=%r ans=%r → %r' % (it[0], it[1], it[2], it[3], it[4]))
print('\nA 未改 %d' % len(skip))
for it in skip[:8]:
    print('  #%s %s %r ans=%r' % it)
print('\nB 族（填空缺空位）%d' % len(B))
for it in random.sample(B, min(14, len(B))):
    print('  #%s 尾=%r ans=%r → 尾=%r' % (it[0], it[2], it[3], it[4]))
print('B 中在池', sum(1 for it in B if it[5] == 1))
con.close()
