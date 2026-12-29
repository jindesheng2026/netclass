# -*- coding: utf-8 -*-
import json
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)

# A: answer 里混入下一题/题型标题残尾
A = c.execute("select id,qtype,answer from questions where answer like '%【%'").fetchall()
A2 = [r for r in A if re.search(u'【(IMG|题型|点睛|分析|解答|点评|答案)', r[2] or '')]
print('A answer 含【残尾：', len(A), '其中疑似标题/解析残尾', len(A2))
for r in A2[:8]:
    print('  ', r[0], r[1], repr(r[2])[:120])

# B: 填空题题干里出现答案值（空格包夹）
rows = c.execute("select id,answer,stem from questions "
                 "where qtype in ('fill','solve') and answer is not null and answer<>''").fetchall()
print('\n填/解有答案', len(rows))
B = []
for qid, ans, stem in rows:
    s = stem or ''
    cand = []
    for v in re.split(u'[；;]|\\s{2,}', ans.strip()):
        v = v.strip().rstrip(u'．。.').strip()
        if not v or len(v) > 18 or u'【' in v or u'\\n' in v:
            continue
        cand.append(v)
    for v in cand:
        core = v
        pat = u'(＝|=|是|为|等于|度数为|长度为|面积为|体积为|取值为)\\s*' + re.escape(core) + u'(\\s*[°．.。、，；）)】]|\\s+[\\u4e00-\\u9fff])'
        m = re.search(pat, s)
        if m:
            B.append((qid, core, s[max(0, m.start() - 18):m.end() + 8], m.start(), len(s)))
            break
print('B 题干里出现答案 候选：', len(B))
for b in B[:12]:
    print('  ', b[0], 'v=', b[1], 'ctx=', repr(b[2]))

# C: 题干尾部「题号．答案值」
C = []
for qid, ans, stem in rows:
    s = (stem or '').rstrip()
    for v in re.split(u'[；;]', ans.strip()):
        v = v.strip().rstrip(u'．。.').strip()
        if not v or len(v) > 18:
            continue
        if re.search(u'(^|\\n)\\s*\\d{1,3}\\s*[．.]\\s*' + re.escape(v) + u'\\s*$', s):
            C.append((qid, v, s[-60:]))
            break
print('\nC 题干尾部「题号．答案」：', len(C))
for x in C[:8]:
    print('  ', x[0], 'v=', x[1], repr(x[2]))

json.dump({'B': [(b[0], b[1], b[3], b[4]) for b in B], 'C': [(x[0], x[1]) for x in C],
           'A': [r[0] for r in A2]}, open(r"E:\jin\netclass\data\_l05_hit.json", 'w', encoding='utf-8'),
          ensure_ascii=False)
print('\n已存 data/_l05_hit.json')
