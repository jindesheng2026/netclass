# -*- coding: utf-8 -*-
"""D439 应用：写库（备份 _d439_bak），保留 notes"""
import json
import sqlite3
import importlib.util
import collections

spec = importlib.util.spec_from_file_location('m', r'E:\jin\netclass\_f12_strip7.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("""select id,resource_id,stem from questions
                      where stem like '%（学生版）%' or stem like '%（解析版）%'
                         or stem like '%👉%'""").fetchall()
print('候选', len(rows))
plan = []
for r in rows:
    new, notes, ch = m.strip_decoration(r['stem'])
    if ch and new != r['stem']:
        plan.append({'id': r['id'], 'rid': r['resource_id'],
                     'old': r['stem'], 'new': new, 'notes': notes})
print('可改', len(plan), '涉及卷', len({p['rid'] for p in plan}))
kinds = collections.Counter()
for p in plan:
    for n in p['notes']:
        kinds[u'👉标签' if n.startswith(u'👉') else (u'组别行' if n == u'组别行' else (u'整行标题' if n.startswith(u'行:') else u'token标题'))] += 1
print('处置类型', kinds.most_common())

cur.execute('drop table if exists _d439_bak')
cur.execute('create table _d439_bak(id integer primary key, stem_old text, stem_new text, notes text)')
for p in plan:
    cur.execute('insert into _d439_bak values(?,?,?,?)',
                (p['id'], p['old'], p['new'], json.dumps(p['notes'], ensure_ascii=False)))
    cur.execute('update questions set stem=? where id=?', (p['new'], p['id']))
con.commit()
print('已写库', cur.execute('select count(*) from _d439_bak').fetchone()[0])
json.dump(plan, open(r"E:\jin\netclass\data\export\_d439_plan.json", 'w', encoding='utf-8'), ensure_ascii=False)
con.close()
