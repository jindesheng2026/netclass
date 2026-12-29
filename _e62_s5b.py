# -*- coding: utf-8 -*-
"""D436 S5 收紧：下标 1 紧邻上标 2（x1，x² / a1 ，a²）"""
import random
import re
import sqlite3

P1 = re.compile(r'[a-z]1[\s、,，]{0,3}[a-z]²')
P2 = re.compile(r'[a-z]²[\s、,，]{0,3}[a-z]1')

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("SELECT id,resource_id,stem FROM questions WHERE pickable=1").fetchall()
hits = [(id_, rid, st or '') for id_, rid, st in rows if P1.search(st or '') or P2.search(st or '')]
print('命中 %d / %d' % (len(hits), len(rows)))
random.seed(5)
for x in random.sample(hits, min(20, len(hits))):
    print('  #%-8d %s' % (x[0], re.sub(r'\s+', ' ', x[2])[:110]))
for q in (1918715,):
    st = con.execute('select stem from questions where id=?', (q,)).fetchone()[0]
    print('报题#%d P1=%s P2=%s' % (q, bool(P1.search(st)), bool(P2.search(st))))
