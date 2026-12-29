# -*- coding: utf-8 -*-
"""型3（中部夹答案）规模与池内占比。"""
import sys, re, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db
A_MARK = re.compile(u'^【(考查知识点|分析|解答|详解|点睛|点评|答案|解析|思路点拨)】')
D_ANS = re.compile(u'^(解|证明|答|分析|点评|解析|思路分析)[：:]')
E_REF = re.compile(u'^(参考答案|答案与解析|答案详解|全解全析)')
F_LINE = re.compile(u'^\\s*\\d+\\s*[.．、]\\s*[A-DＡ-Ｄ]\\s*[，,、]?\\s*(解析|提示|详解)?')
C_STEP = re.compile(u'^(去括号得|移项得|合并同类项得|系数化为|原式\\s*=|两边同)')

def hit_line(lines):
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        for rx, name in ((A_MARK, 'A'), (E_REF, 'E'), (D_ANS, 'D'), (F_LINE, 'F'), (C_STEP, 'C')):
            if rx.search(s):
                return i, name
    return None, None

rows = []
pk = collections.Counter()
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
            i, name = hit_line(lines)
            if name is None:
                continue
            k = sum(1 for x in lines[:i] if x.strip())
            n = sum(1 for x in lines if x.strip())
            if 0 < k < n - 1:
                pk[q[3]] += 1
                rows.append((q[1], q[0], q[2], q[3], name, k, n, s))
print('型3 池分布', pk.most_common(), '合计', len(rows))
random.seed(41)
print('\n=== 型3 pickable=1 抽样 12 ===')
one = [r for r in rows if r[3] == 1]
for r in random.sample(one, min(12, len(one))):
    print('\nrid=%s seq=%s %s 首行%d/%d' % (r[0], r[2], r[4], r[5], r[6]))
    print('  ', r[7].replace('\n', ' / ')[:190])
