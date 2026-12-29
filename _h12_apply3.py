# -*- coding: utf-8 -*-
"""D441 补丁：Q\\n\\ 属于同一处 ∴（原 \\ 是该 cmap 的噪声），合并为单个 ∴"""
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
    t = THR.sub(u'\\1∴\\2', t)
    t = BEC.sub(u'\\1∵', t)
    t = CIRC.sub(u'⊙\\1', t)
    return t


bak = cur.execute('select id, field, old, new from _d441_b2_bak').fetchall()
qn, occ = 0, 0
for b in bak:
    if not THR.search(b['old'] or ''):
        continue
    f, qid = b['field'], b['id']
    nw = fix(b['old'])
    cur_t = cur.execute('select %s from questions where id=?' % f, (qid,)).fetchone()[0] or ''
    if nw == cur_t:
        continue
    diff = len(cur_t) - len(nw)
    if diff <= 0:
        print('!! 异常 #%s %s diff=%d' % (qid, f, diff))
        continue
    qn += 1
    occ += diff
    cur.execute('update questions set %s=? where id=?' % f, (nw, qid))
    cur.execute('update _d441_b2_bak set new=? where id=? and field=?', (nw, qid, f))
con.commit()
print('合并 ∴ 重复符 %d 题，%d 处' % (qn, occ))
r = cur.execute('select stem,analysis from questions where id=1919616').fetchone()
print('ana:', repr(r['analysis']))
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
con.close()
