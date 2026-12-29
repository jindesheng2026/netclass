# -*- coding: utf-8 -*-
"""剩余待定清单：730 处（三元形态/下标冲突）-> CSV"""
import os, re, csv, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG2 = re.compile(r'(【IMG:[^】]*】)')
SUPMAP = str.maketrans('0123456789', '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
pat = re.compile(r'([A-Za-z])([0-9]{1,2})(?![0-9])')
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rows = cur.execute("""SELECT q.id,q.resource_id,q.stem,q.options,q.analysis,r.name FROM questions q JOIN resources r ON q.resource_id=r.id
 WHERE q.qtype='choice' AND (r.subject LIKE '%数学%' OR r.name LIKE '%数学%')""").fetchall()
out = []
for qid, rid, stem, opts, ana, name in rows:
    txt = (stem or '') + (opts or '') + (ana or '')
    up = set((m.group(1), m.group(2)) for m in re.finditer(r'(.)([\u00b2\u00b3\u2074-\u2079])', txt))
    down = set(m.group(1) for m in re.finditer(r'(.)[\u2080-\u2089]', txt))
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
                if (b, d.translate(SUPMAP)) not in up:
                    continue
                nxt = p[m.end()] if m.end() < len(p) else ''
                if b in down:
                    reason = '同字母下标冲突(疑下标)'
                elif nxt.isalpha():
                    k2 = m.start() - 1
                    reason = '三元形态无系数(疑a2k下标)' if not (k2 >= 1 and p[k2 - 1].isdigit()) else '待核'
                else:
                    reason = '待核'
                ctx = p[max(0, m.start() - 15):m.end() + 15].replace('\n', ' ')
                out.append([qid, rid, name, f, m.group(0), reason, ctx])
wp = os.path.join(BASE, 'data', 'export', 'D9F_剩余待定_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['qid', 'rid', '卷名', '字段', '命中', '原因', '上下文'])
    w.writerows(out)
print('剩余 %d 处 / %d 题 -> %s' % (len(out), len(set(x[0] for x in out)), wp))
con.close()
