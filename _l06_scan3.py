# -*- coding: utf-8 -*-
import json
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)

TAG_RE = re.compile(u'【(题型|点睛|分析|解答|点评|答案|解析|详解|考点|专题|小问|注意)')
UNIT = u'(°|℃|度|米|厘米|分米|毫米|cm|m|dm|mm|千米|kg|g|N|J|W|V|A|Ω|Pa|元|个|人|只|次|种|条|张|块|秒|分|小时|分钟|天|年|月|吨|升|毫升|立方米|平方米|平方厘米|万元|亿元|％|%)?'
TAIL_OK = re.compile(u'^\\s*' + UNIT + u'\\s*[．.。]?\\s*（[^）]{0,50}）?\\s*'
                      u'(\\s*\\n\\s*【IMG:[^】]*】\\s*)*' u'(\\s*\\n\\s*\\d{1,3}\\s*[．.]\\s*)?$')

A = []
for q, t, a, s in c.execute("select id,qtype,answer,stem from questions "
                            "where answer like '%【%'"):
    if TAG_RE.search(a):
        A.append((q, t, a))
print('A answer 混入标题/解析标签：', len(A), '含【IMG的', sum(1 for x in A if '【IMG' in x[2]))
for x in A[:10]:
    print('   ', x[0], x[1], repr(x[2])[:110])

B, C = [], []
for q, t, a, s in c.execute("select id,qtype,answer,stem from questions "
                            "where qtype in ('fill','solve') and answer is not null and answer<>''"):
    s = s or ''
    vs = []
    for v in re.split(u'[；;]', a.strip()):
        v = v.strip().rstrip(u'．。.').strip()
        if v and len(v) <= 18 and u'【' not in v and u'\\n' not in v:
            vs.append(v)
    if not vs:
        continue
    if s:
        for v in vs:
            m = re.search(u'(^|\\n)\\s*(\\d{1,3})\\s*[．.]\\s*' + re.escape(v) + u'\\s*$', s.rstrip())
            if m and int(m.group(2)) <= 120:
                C.append((q, v))
                break
    for v in vs:
        m = re.search(u'\\s' + re.escape(v) + u'\\s|\\s' + re.escape(v) + u'\\s*[．.。，]', s)
        if not m:
            continue
        if s[:m.start()].count(v) > 0:
            continue
        after = s[m.end() - 1:] if m.group(0)[-1] in u'．.。，' else s[m.end():]
        if TAIL_OK.match(after):
            B.append((q, v, s[max(0, m.start() - 22):m.end() + 20].replace('\n', ' / ')))
            break
print('\nC 尾部「题号.答案」残尾：', len(C), [x[0] for x in C])
print('\nB 题干答案在句末空位（严格）：', len(B))
for x in B[:16]:
    print('   ', x[0], 'v=', x[1], repr(x[2]))

json.dump({'A': [(x[0], x[1]) for x in A], 'B': B, 'C': [(x[0], x[1]) for x in C]},
          open(r"E:\jin\netclass\data\_l06_hit.json", 'w', encoding='utf-8'), ensure_ascii=False)
print('\n已存 data/_l06_hit.json')
