# -*- coding: utf-8 -*-
"""精确复核：用与 _d9f_all.py 相同的判据，统计库里还能再改多少处（应为 0）"""
import os, re, sys, json, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG2 = re.compile(r'(【IMG:[^】]*】)')
SUPMAP = str.maketrans('0123456789', '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
SUPSET = set('\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rows = cur.execute("""SELECT q.id,q.stem,q.options,q.analysis FROM questions q JOIN resources r ON q.resource_id=r.id
 WHERE q.qtype='choice' AND (r.subject LIKE '%数学%' OR r.name LIKE '%数学%')""").fetchall()

pat = re.compile(r'([A-Za-z])([0-9]{1,2})(?![0-9])')
left = 0
samples = []
for qid, stem, opts, ana in rows:
    txt = (stem or '') + (opts or '') + (ana or '')
    sup_ctx = set((m.group(1), m.group(2)) for m in re.finditer(r'(.)([\u00b2\u00b3\u2074-\u2079])', txt))
    hits = []
    for f, val in (('stem', stem), ('options', opts), ('analysis', ana)):
        if not val:
            continue
        parts = IMG2.split(val)
        for k, p in enumerate(parts):
            if k % 2:
                continue
            for m in pat.finditer(p):
                b, d = m.group(1), m.group(2)
                if d not in ('2', '3'):
                    continue
                j = m.start() - 1
                while j >= 0 and p[j] in ' \u3000':
                    j -= 1
                if b.isupper() and (j < 0 or not p[j].isupper()):
                    continue
                if (b, d.translate(SUPMAP)) in sup_ctx:
                    hits.append('%s:%s' % (f, m.group(0)))
    if hits:
        left += len(hits)
        if len(samples) < 10:
            samples.append((qid, hits[:4]))
print('数学选择题 %d 道；仍可被规则改动的处数 = %d' % (len(rows), left))
for qid, h in samples:
    print('  #%d %s' % (qid, h))
con.close()
