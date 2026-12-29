# -*- coding: utf-8 -*-
"""干跑 issue_gate：只判不写，看一卷里会命中几题。"""
import os, sys, sqlite3
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import issue_gate as IG
print('CHECKS', [c[0] for c in IG.CHECKS])
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for rid in (44505, 32540, 47629):
    rows = c.execute('SELECT id,stem,answer,analysis FROM questions WHERE resource_id=?', (rid,)).fetchall()
    n = 0
    per = {}
    for qid, stem, ans, ana in rows:
        for code, fn, cn in IG.CHECKS:
            try:
                if fn(stem, ans, ana):
                    n += 1
                    per[code] = per.get(code, 0) + 1
            except Exception as e:
                print('  err', code, e)
    print(rid, '题', len(rows), '命中', n, per)
