# -*- coding: utf-8 -*-
r"""fix_quanp.py —— 还原被误标成上标的题号后数字

形态：`（1）³.68-0.82` —— 原为 `（1）3.68-0.82`，题号 (1) 后面的系数 3 被标成了 ³。
判据：全角/半角括号里只有一位数字，紧跟 ²/³。括号里含字母的不动（那是真幂，如 (a+1)²）。
默认 dry-run。
"""
import sqlite3, re, json, sys

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
PAT = re.compile(r'([（(])([1-9])([）)])[²³]')
NUM = {'²': '2', '³': '3'}


def fix(t):
    if not t:
        return t
    return PAT.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + NUM[m.group(0)[-1]], t)


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select id,stem,options,answer,analysis from questions where pickable=1 "
                 "and (stem like '%）²%' or stem like '%）³%' or stem like '%）²%' "
                 "or options like '%）²%' or options like '%）³%' or analysis like '%）²%' "
                 "or analysis like '%）³%' or stem like '%)²%' or stem like '%)³%')").fetchall()
hit = []
for r in rows:
    ns = fix(r['stem'])
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        opts = []
    no = [fix(o) for o in opts]
    na = fix(r['answer'])
    nn = fix(r['analysis'])
    if (ns, no, na, nn) != (r['stem'], opts, r['answer'], r['analysis']):
        hit.append((r, ns, no, na, nn))

print('需还原 %d 题' % len(hit))
for r, s, o, a, an in hit[:6]:
    print('  #%d  %r -> %r' % (r['id'], (r['stem'] or '')[:50], (s or '')[:50]))
if APPLY:
    for r, s, o, a, an in hit:
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',
                  (s, json.dumps(o, ensure_ascii=False), a, an, r['id']))
    c.commit()
    print('已还原 %d 题' % len(hit))
else:
    print('dry-run。加 --apply 执行。')
c.close()
