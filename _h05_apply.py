# -*- coding: utf-8 -*-
"""D441 写库：⊥ 被抽成 ^ → 还原 ⊥"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

PERP = re.compile(u'(?<![A-Za-z0-9])([A-Z][A-Z0-9]{0,2})\\s*\\^\\s*([A-Z][A-Z0-9]{0,2})(?![0-9A-Za-z(])')


def fix_text(t):
    if not t or '^' not in t:
        return t, 0
    new, n = PERP.subn(u'\\1⊥\\2', t)
    return new, n


cur.execute('drop table if exists _d441_bak')
cur.execute('create table _d441_bak(id integer, field text, old text, new text, primary key(id, field))')
rows = cur.execute("select id,stem,analysis,options from questions where stem like '%^%' or analysis like '%^%' or options like '%^%'").fetchall()
qn, occ = 0, 0
for r in rows:
    changed = {}
    for f in ('stem', 'analysis', 'options'):
        t = r[f]
        new, n = fix_text(t)
        if n and new != t:
            changed[f] = (t, new)
            occ += n
    if changed:
        qn += 1
        for f, (o, nw) in changed.items():
            cur.execute('insert into _d441_bak values(?,?,?,?)', (r['id'], f, o, nw))
            cur.execute('update questions set %s=? where id=?' % f, (nw, r['id']))
con.commit()
print('⊥ 写库 %d 题，%d 处' % (qn, occ))
for qid in (1919616,):
    r = cur.execute('select stem,analysis from questions where id=?', (qid,)).fetchone()
    print('#%s stem: %r' % (qid, r['stem'][:120]))
    print('#%s ana : %r' % (qid, (r['analysis'] or '')[:120]))
left = cur.execute("select count(*) from questions where stem like '%^%' or analysis like '%^%'").fetchone()[0]
print('仍含 ^ 的题 %d' % left)
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
con.close()

