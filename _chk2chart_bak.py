# -*- coding: utf-8 -*-
"""用 _q2chart_bak 里的原始（未修）题干验证判据是否命中"""
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import db

HINT = re.compile(u'下表|统计表|如下表|表中|表格')
TOK = re.compile(r'[^\s]+')
NUMISH = re.compile(r'^[-+﹣－]?\d+(\.\d+)?%?$|^[A-Za-z]{1,2}$|^[（(]?[A-Za-z0-9]{1,3}[)）]$')


def judge(stem):
    if '|' in stem or not HINT.search(stem):
        return None
    lines = [l.strip() for l in stem.split('\n') if l.strip()]
    best = None
    for i in range(len(lines)):
        if i + 2 >= len(lines):
            break
        toks0 = TOK.findall(lines[i])
        n = len(TOK.findall(lines[i + 1]))
        if not (3 <= n <= 8):
            continue
        if len(toks0) not in (n, n - 1):
            continue
        j = i + 1
        while j < len(lines) and len(TOK.findall(lines[j])) == n:
            j += 1
        run = j - i
        if run < 3:
            continue
        good = total = 0
        for k in range(i + 1, j):
            for t in TOK.findall(lines[k])[1:]:
                total += 1
                if NUMISH.match(t):
                    good += 1
        if total and good / float(total) >= 0.80:
            cand = (run, n, i, j)
            if not best or cand[0] > best[0]:
                best = cand
    return best


with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute('select id,stem from _q2chart_bak').fetchall()
for qid, stem in rows:
    print('=' * 90)
    print('#' + str(qid), '命中', judge(stem))
    for k, l in enumerate([x.strip() for x in stem.split('\n') if x.strip()]):
        print('  [%d] %r toks=%d' % (k, l, len(TOK.findall(l))))
