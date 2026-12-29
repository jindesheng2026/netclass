# -*- coding: utf-8 -*-
"""D441 同源符号：Q→∴、行首 \\→∵、eO→⊙O"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

THR = re.compile(u'(^|\\n)Q[ \\u3000]*(\\n)[ \\u3000]*\\\\')
BEC = re.compile(u'(^|\\n)[ \\u3000]*\\\\[ \\u3000]*(?=[A-Z0-9\\u4e00-\\u9fff])')
CIRC = re.compile(u'(?<![A-Za-z0-9.])e[ \\u3000]*([OABCNPQ])(?=[ \\u3000]*[的为中上内相])')


def fix(t):
    if not t:
        return t, 0
    n0 = 0
    t, a = THR.subn(u'\\1∴\\2∵', t)
    t, b = BEC.subn(u'\\1∵', t)
    t, c = CIRC.subn(u'⊙\\1', t)
    return t, a + b + c


cur.execute('drop table if exists _d441_b2_bak')
cur.execute('create table _d441_b2_bak(id integer, field text, old text, new text, primary key(id, field))')
rows = cur.execute("select id,stem,analysis,options from questions where stem like '%\\%' or analysis like '%\\%' "
                   "or stem like '%Q%' or analysis like '%Q%' or stem like '%e%' or analysis like '%e%' "
                   "or options like '%\\%' or options like '%e%'").fetchall()
qn, occ = 0, 0
for r in rows:
    ch = {}
    for f in ('stem', 'analysis', 'options'):
        t = r[f]
        new, n = fix(t)
        if n and new != t:
            ch[f] = (t, new)
            occ += n
    if ch:
        qn += 1
        for f, (o, nw) in ch.items():
            cur.execute('insert into _d441_b2_bak values(?,?,?,?)', (r['id'], f, o, nw))
            cur.execute('update questions set %s=? where id=?' % f, (nw, r['id']))
con.commit()
print('同源符号写库 %d 题，%d 处' % (qn, occ))
for qid in (1919616, 1258614, 1838823):
    r = cur.execute('select stem,analysis from questions where id=?', (qid,)).fetchone()
    print('#%s stem: %r' % (qid, (r['stem'] or '')[:90]))
    print('#%s ana : %r' % (qid, (r['analysis'] or '')[:150]))
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
con.close()
