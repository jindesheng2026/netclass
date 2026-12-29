# -*- coding: utf-8 -*-
"""D441 次族精确化 + 剩余 ^ 形态"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

PERP = re.compile(u'(?<![A-Za-z0-9])([A-Z][A-Z0-9]{0,2})\\s*\\^\\s*([A-Z][A-Z0-9]{0,2})(?![0-9A-Za-z(])')
left = 0
for r in cur.execute("select stem,analysis,options from questions where stem like '%^%' or analysis like '%^%' or options like '%^%'"):
    for f in ('stem', 'analysis', 'options'):
        left += len(PERP.findall(r[f] or ''))
print('剩余「字母 ^ 字母」', left)

BEC = re.compile(u'(^|\\n)\\\\[ \\u3000]*([A-Z0-9][A-Z0-9]{0,3})\\s*[=＝]')
THR = re.compile(u'(^|\\n)Q[ \\u3000]*\\n[ \\u3000]*\\\\')
CIRC = re.compile(u'(?<![A-Za-z0-9.])e[ \\u3000]*([OABCNPQ])[ \\u3000]*(的|为|中|上|内|相)')
BEC_CN = re.compile(u'(^|\\n)\\\\[ \\u3000]*([A-Z][A-Z0-9]{0,3})\\s*(?:[为是的]|\\n)')

cnt = {'bec': 0, 'thr': 0, 'circ': 0, 'bec_cn': 0}
smp = {k: [] for k in cnt}
for r in cur.execute("select id,stem,analysis from questions where stem like '%\\%' or analysis like '%\\%' or stem like '%Q%' or analysis like '%Q%' or stem like '%e%' or analysis like '%e%'"):
    for f in ('stem', 'analysis'):
        t = r[f] or ''
        for k, p in (('bec', BEC), ('thr', THR), ('circ', CIRC), ('bec_cn', BEC_CN)):
            ms = list(p.finditer(t))
            if ms:
                cnt[k] += len(ms)
                if len(smp[k]) < 6:
                    m = ms[0]
                    smp[k].append((r['id'], f, t[max(0, m.start() - 20):m.end() + 20].replace('\n', '⏎')))
for k in cnt:
    print('===', k, cnt[k])
    for it in smp[k]:
        print('  #%s [%s] %r' % it)
con.close()
