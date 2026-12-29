# -*- coding: utf-8 -*-
r"""scan_stem_ana2.py —— B 类收紧 + C 类确认

B 收紧：解析片段 ≥40 字出现在题干，且片段内含结论词（故答案为/故选/综上/∴/即/答案为/得）
C 确认：打印题干尾部，看页脚形态
"""
import sqlite3, re

DB = r'E:\jin\netclass\data\app.db'
WS = re.compile(r'\s+')
CONC = re.compile(r'故答案为|故选|故本题|答案为|综上|因此|即|得|∴|所以')
ph_c = re.compile(r'\n\s*页\s*\n[^\n]{2,30}(?:难点|专题|考点|模块|题型|讲|练)')
ph_c2 = re.compile(r'\n\s*页\s*\n\s*\n?[^\n]{0,25}(?:难点|专题|考点|模块)\s*\d+')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute(
    "select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.analysis from questions q "
    "where q.pickable=1 and q.qtype in ('solve','fill','choice') "
    "and length(q.stem)>80 and length(q.analysis) between 80 and 4000")
B, C = [], []
for r in rows:
    s = r['stem'] or ''
    a = r['analysis'] or ''
    ns = WS.sub('', s)
    na = WS.sub('', a)
    done = False
    for i in range(0, len(na) - 40, 8):
        w = na[i:i + 40]
        if w in ns and CONC.search(w):
            j = 40
            while i + j < len(na) and na[i:i + j + 1] in ns:
                j += 1
            B.append((r, na[i:i + j]))
            done = True
            break
    if ph_c.search(s) or ph_c2.search(s):
        C.append(r)

print('B(收紧) %d 题 / %d 卷' % (len(B), len(set(x[0]['resource_id'] for x in B))))
for r, h in B[:8]:
    print('  #%d 卷%d 重叠%d字: %r' % (r['id'], r['resource_id'], len(h), h[:70]))
print()
print('C %d 题 / %d 卷' % (len(C), len(set(x['resource_id'] for x in C))))
for r in C[:8]:
    print('  #%d 卷%d 尾80: %r' % (r['id'], r['resource_id'], (r['stem'] or '')[-80:]))
c.close()
