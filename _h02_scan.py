# -*- coding: utf-8 -*-
"""D441 扫描：⊥ 被抽成 ^、⊙ 抽成 e、∵ 抽成反斜杠、∴ 抽成 Q"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

PERP = re.compile(u'([A-Z][A-Z0-9]{0,2})[ \\u3000]*\\^[ \\u3000]*([A-Z][A-Z0-9]{0,2})')
CIRC = re.compile(u'e[ \\u3000]+[A-Z]\\s*[为是的]')
BECAUSE = re.compile(u'^\\\\[A-Z]{1,3}[ \\u3000]*[=＝]')
THEREFORE = re.compile(u'Q[ \\u3000]*\\n[ \\u3000]*\\\\')

stat = {'perp': 0, 'circ': 0, 'because': 0, 'therefore': 0}
samples = {k: [] for k in stat}
rows = cur.execute("select id,resource_id,qtype,stem,options,answer,analysis from questions "
                   "where stem like '%^%' or analysis like '%^%' or stem like '%\\%' "
                   "or analysis like '%\\%' or stem like '% e %' or analysis like '% e %'").fetchall()
print('粗筛行', len(rows))
for r in rows:
    s = r['stem'] or ''
    a = r['analysis'] or ''
    for txt, field in ((s, 'stem'), (a, 'analysis')):
        ms = list(PERP.finditer(txt))
        if ms and not re.search(u'\\^(\\(|\\d)', txt[max(0, ms[-1].start() - 3):ms[-1].end() + 3]):
            stat['perp'] += 1
            if len(samples['perp']) < 14:
                samples['perp'].append((r['id'], field, txt[max(0, ms[0].start() - 40):ms[0].end() + 30].replace('\n', '⏎')))
        if CIRC.search(txt) and len(samples['circ']) < 6:
            samples['circ'].append((r['id'], field, CIRC.search(txt).group(0)))
        if BECAUSE.search(txt) and len(samples['because']) < 6:
            samples['because'].append((r['id'], field, txt[:60].replace('\n', '⏎')))
        if THEREFORE.search(txt) and len(samples['therefore']) < 6:
            samples['therefore'].append((r['id'], field, txt[:60].replace('\n', '⏎')))
for k in stat:
    print('\n=== %s %d' % (k, stat[k]))
    for it in samples[k]:
        print('  #%s [%s] %r' % it)
con.close()
