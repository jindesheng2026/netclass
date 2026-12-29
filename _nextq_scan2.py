# -*- coding: utf-8 -*-
"""扫「题干吞进下一题」v2：题号行必须带出处括号或题面起始词，排除知识点条目/答案页。"""
import sys, re, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db

R_QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
R_OPT = re.compile(u'^[A-DＡ-Ｄ][．.、]')
R_SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
R_START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察|如图所示的)')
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
            hit = None
            for i, ln in enumerate(lines):
                t = ln.strip()
                if not t or R_OPT.match(t):
                    continue
                m = R_QNO.match(t)
                if not m:
                    continue
                body = m.group(2)
                if len(body) < 18 or len(t) > 90:
                    continue
                okn = bool(R_SRC.search(body)) or bool(R_START.match(body))
                if not okn:
                    continue
                if u'：' in body[:6] or u':' in body[:6]:
                    continue
                hit = (i, int(m.group(1)), t)
                break
            if not hit:
                continue
            pos = sum(1 for x in lines[:hit[0]] if x.strip())
            n = len(ne)
            t = '型A-开头' if pos == 0 else ('型B-尾部' if pos >= n - 2 else '型C-中部')
            near = abs(hit[1] - (q[2] or 0)) <= 1
            kind[(t, '相邻' if near else '远')] += 1
            rows.append((q[1], q[0], q[2], q[3], t, hit[1], hit[0], n, clean(s)))

print('命中', len(rows))
print('分型', kind.most_common())
random.seed(71)
for t in ('型B-尾部', '型C-中部'):
    sub = [r for r in rows if r[4] == t]
    print('\n=== %s 抽样 12（共%d，池内%d）===' % (t, len(sub), sum(1 for r in sub if r[3] == 1)))
    for r in random.sample(sub, min(12, len(sub))):
        print('\nrid=%s seq=%s 内题号%s 行%d/%d pk=%s' % (r[0], r[2], r[5], r[6], r[7], r[3]))
        print('  ', r[8].replace('\n', ' / ')[:190])
