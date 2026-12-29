# -*- coding: utf-8 -*-
"""D441 次族测量：⊙ 抽成 e、∵ 抽成 \\、∴ 抽成 Q"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

CIRC = re.compile(u'(?<![A-Za-z])e[ \\u3000]*([A-Z])[ \\u3000]*的?[为是中上内]?')
BEC = re.compile(u'(^|\\n)\\\\[ \\u3000]*([A-Z][A-Z0-9]{0,3})\\s*[=＝]')
THR = re.compile(u'(^|\\n)Q[ \\u3000]*\\n[ \\u3000]*\\\\')
THR2 = re.compile(u'(^|\\n)Q[ \\u3000]*\\n')

cnt = {'circ': 0, 'bec': 0, 'thr': 0}
samples = {k: [] for k in cnt}
for r in cur.execute("select id,stem,analysis from questions where stem like '% e%' or analysis like '% e%' or stem like '%\\%' or analysis like '%\\%' or stem like '%Q%' or analysis like '%Q%'"):
    for f in ('stem', 'analysis'):
        t = r[f] or ''
        for k, p in (('circ', CIRC), ('bec', BEC), ('thr', THR)):
            ms = list(p.finditer(t))
            if ms:
                cnt[k] += len(ms)
                if len(samples[k]) < 8:
                    m = ms[0]
                    samples[k].append((r['id'], f, t[max(0, m.start() - 25):m.end() + 25].replace('\n', '⏎')))
for k in cnt:
    print('===', k, cnt[k])
    for it in samples[k]:
        print('  #%s [%s] %r' % it)
con.close()
