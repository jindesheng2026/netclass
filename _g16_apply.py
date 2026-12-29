# -*- coding: utf-8 -*-
"""D440 写库：A 分数残片（=答案）+ B 填空尾部补空位与句号"""
import importlib.util
import json
import sqlite3

spec = importlib.util.spec_from_file_location('fx', r'E:\jin\netclass\_g14_fixer.py')
fx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fx)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("select id,resource_id,qtype,stem,answer,pickable from questions where qtype in ('fill','judge','solve')").fetchall()
plan_a, plan_b = [], []
for r in rows:
    new, notes, ch = fx.fix(r['stem'], r['answer'], r['qtype'])
    if not ch:
        continue
    kind = 'A' if 'A' in ''.join(notes) else 'B'
    (plan_a if kind == 'A' else plan_b).append((r['id'], r['stem'], new, kind))

cur.execute('drop table if exists _d440_bak')
cur.execute('create table _d440_bak(id integer primary key, kind text, stem_old text, stem_new text)')
for qid, old, new, kind in plan_a + plan_b:
    cur.execute('insert into _d440_bak values(?,?,?,?)', (qid, kind, old, new))
    cur.execute('update questions set stem=? where id=?', (new, qid))
con.commit()
print('A 写库 %d，B 写库 %d，合计 %d' % (len(plan_a), len(plan_b), len(plan_a) + len(plan_b)))
for qid in (1700868, 1752126, 1734499, 1747503, 1757220):
    r = cur.execute('select stem from questions where id=?', (qid,)).fetchone()
    if r:
        print('#%s → %r' % (qid, r['stem'][-60:]))
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('残余未闭合分数（有答案）', cur.execute(
    "select count(*) from questions where (stem like '%)/%' or stem like '%）/%') and answer<>''").fetchone()[0])
con.close()
