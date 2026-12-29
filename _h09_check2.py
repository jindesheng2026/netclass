# -*- coding: utf-8 -*-
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = con.cursor()
bak = [(r[0], r[1]) for r in cur.execute('select id,field from _d441_b2_bak')]
print('本次改动行', len(bak))

pats = [('bacslash', u'∵\\\\'),
        ('latex', u'∵(frac|dfrac|sqrt|text|left|right|begin)'),
        ('circnum', u'⊙\\d'),
        ('circlow', u'⊙[a-z]')]
bad = {k: [] for k, _ in pats}
for qid, f in bak:
    t = cur.execute('select %s from questions where id=?' % f, (qid,)).fetchone()[0] or ''
    for key, pat in pats:
        for m in re.finditer(pat, t):
            if len(bad[key]) < 6:
                bad[key].append((qid, f, t[max(0, m.start() - 20):m.end() + 20].replace('\n', '⏎')))
for k, v in bad.items():
    print('\n[%s] %d' % (k, len(v)))
    for it in v:
        print('   #%s [%s] %r' % it)
con.close()
