# -*- coding: utf-8 -*-
"""扫描 v2：数学选择题选项里"指数上标丢失"（收紧判据）"""
import os, re, sys, json, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
IMG = re.compile(r'【IMG:[^】]*】')
UNIT = ('cm', 'dm', 'mm', 'km', 'kg', 'mL', 'm3', 'm2', 'dm3', 'dm2', 'cm3', 'cm2', 't', 'g', 'L', 's')
# 单字母变量后紧跟 1~3 位数字，且前面不是小数点、后面不是单位/字母数字
SUP = re.compile(r'(?<![A-Za-z0-9.])[xynabcmptk]([0-9]{1,3})(?![0-9A-Za-z])')
rows = cur.execute("SELECT q.id, q.resource_id, q.qtype, q.options FROM resources r JOIN questions q "
                   "ON q.resource_id=r.id WHERE q.qtype IN ('choice','multi') AND r.subject='数学'").fetchall()
hit, rids = [], collections.Counter()
for qid, rid, qt, opts in rows:
    try:
        o = json.loads(opts or '[]')
    except Exception:
        o = []
    found = []
    for x in o:
        t = IMG.sub('', x or '')
        for m in SUP.finditer(t):
            v = m.group(0)
            tail = t[m.end():m.end() + 3].lower()
            if tail.startswith(UNIT):
                continue
            found.append(v)
    if found:
        hit.append((qid, rid, found[:6], ' | '.join(IMG.sub('', x or '')[:36] for x in o)[:90]))
        rids[rid] += 1
print('命中题数', len(hit), '涉及卷', len(rids))
print('卷 TOP12', rids.most_common(12))
print('\n样例 25：')
for h in hit[:25]:
    print('  #%-9s rid=%-6s %-22s %s' % (h[0], h[1], ','.join(h[2]), h[3]))
print('\n本题四题：', [h for h in hit if h[0] in (990085, 990088, 990090, 990093)])
# 卷5909 全部选择题命中
print('\n卷 5909 命中：')
for h in hit:
    if h[1] == 5909:
        print('  #%-9s %-22s %s' % (h[0], ','.join(h[2]), h[3]))
con.close()
