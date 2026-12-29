# -*- coding: utf-8 -*-
"""扫「题干吞进下一题」：题干里出现行首主题号行（1．/2. 这类），按位置与题号值分型。"""
import sys, re, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db

R_QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
R_OPT = re.compile(u'^[A-DＡ-Ｄ][．.、]')
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

rows = []
kind = collections.Counter()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur = c.execute('select id,resource_id,seq,pickable,stem from questions')
    while True:
        b = cur.fetchmany(2000)
        if not b:
            break
        for q in b:
            s = q[4] or ''
            lines = s.split('\n')
            ne = [x for x in lines if x.strip()]
            if len(ne) < 2:
                continue
            hits = []
            for i, ln in enumerate(lines):
                t = ln.strip()
                if not t or R_OPT.match(t):
                    continue
                m = R_QNO.match(t)
                if not m:
                    continue
                body = m.group(2)
                if len(body) < 8 or len(t) > 80:
                    continue
                hits.append((i, int(m.group(1)), t))
            if not hits:
                continue
            pos = sum(1 for x in lines[:hits[0][0]] if x.strip())
            n = len(ne)
            t = '型A-开头' if pos == 0 else ('型B-尾部' if pos >= n - 2 else '型C-中部')
            near = any(abs(v - (q[2] or 0)) <= 1 for _, v, _ in hits)
            kind[(t, '相邻题号' if near else '远题号')] += 1
            rows.append((q[1], q[0], q[2], q[3], t, near, len(hits), clean(s)))

print('总命中', len(rows))
print('分型×题号', kind.most_common())
for t in ('型A-开头', '型B-尾部', '型C-中部'):
    print(t, sum(v for (tt, _), v in kind.items() if tt == t))

random.seed(61)
for t in ('型B-尾部', '型C-中部'):
    sub = [r for r in rows if r[4] == t and r[3] == 1]
    print('\n=== %s 池内抽样 12（共%d）===' % (t, len(sub)))
    for r in random.sample(sub, min(12, len(sub))):
        print('\nrid=%s seq=%s 命中%d' % (r[0], r[2], r[6]))
        print('  ', r[7].replace('\n', ' / ')[:200])
