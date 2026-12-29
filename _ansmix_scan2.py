# -*- coding: utf-8 -*-
"""题干混入答案段 v2：行首锚定判据，按「首个命中行」位置分三型统计。"""
import sys, re, time, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db

A_MARK = re.compile(u'^【(考查知识点|分析|解答|详解|点睛|点评|答案|解析|思路点拨)】')
D_ANS = re.compile(u'^(解|证明|答|分析|点评|解析|思路分析)[：:]')
E_REF = re.compile(u'^(参考答案|答案与解析|答案详解|全解全析)')
F_LINE = re.compile(u'^\\s*\\d+\\s*[.．、]\\s*[A-DＡ-Ｄ]\\s*[，,、]?\\s*(解析|提示|详解)?')
C_STEP = re.compile(u'^(去括号得|移项得|合并同类项得|系数化为|原式\\s*=|两边同)')
B_SEL = re.compile(u'(故选\\s*[：:]?\\s*[A-DＡ-Ｄ]|故答案为|故填)')

def first_hit_line(lines):
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        for rx, name in ((A_MARK, 'A'), (E_REF, 'E'), (D_ANS, 'D'), (F_LINE, 'F'), (C_STEP, 'C')):
            if rx.search(s):
                return i, name
    return None, None

def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

t0 = time.time()
tot = 0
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
            tot += 1
            s = q[4] or ''
            lines = [x for x in s.split('\n')]
            nonempty = [x for x in lines if x.strip()]
            i, name = first_hit_line(lines)
            if name is None:
                continue
            # 首个命中在非空行里的序号
            k = sum(1 for x in lines[:i] if x.strip())
            n = len(nonempty)
            if k == 0:
                t = '型1-开头'
            elif k >= n - 1 and n >= 3:
                t = '型2-尾部'
            else:
                t = '型3-中部'
            kind[(t, name)] += 1
            rows.append((q[1], q[0], q[2], q[3], t, name, k, n, clean(s)))

print('总', tot, '命中', len(rows), '约%.2f%%' % (len(rows) * 100.0 / tot), '%.0fs' % (time.time() - t0))
print('分型×判据', kind.most_common())
for t in ('型1-开头', '型2-尾部', '型3-中部'):
    print(t, sum(v for (tt, _), v in kind.items() if tt == t))

random.seed(21)
for t in ('型1-开头', '型2-尾部'):
    sub = [r for r in rows if r[4] == t]
    print('\n=== %s 抽样 10 ===' % t)
    for r in random.sample(sub, min(10, len(sub))):
        print('\nrid=%s seq=%s pk=%s 首行%d/%d %s' % (r[0], r[2], r[3], r[6], r[7], r[5]))
        print('  ', r[8].replace('\n', ' / ')[:170])
