# -*- coding: utf-8 -*-
r"""fix_verhdr2.py —— 只清「粘在文本末尾」的版本页眉片段

形态：【IMG:xxx.png】 第十章 浮力（提分卷）（解析版）
      …故答案为 2n(n-3)(n+3)．（解析版）
不动正文里的「（二）语言文字运用Ⅱ（本题共 2 小题，11 分）」（那是阅读材料的一部分）。
只削尾部：从最后一个非空白块起、含版本标签、总长 < 40 字的片段。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\版本页眉残留_20261205.csv'
APPLY = '--apply' in sys.argv

TAG2 = re.compile(r'[（(]\s*(?:解析版|学生版|原卷版|教师版|答案版)\s*[)）]')

def cut(text):
    """只削结尾：优先保留到最后一个】；否则删末尾含标签的短行"""
    if not text or not TAG2.search(text):
        return text
    p = text.rfind('】')
    if p >= 0:
        tail = text[p + 1:]
        if TAG2.search(tail) and len(re.sub(r'\s+', '', tail)) < 40:
            return text[:p + 1].rstrip()
    lines = text.split('\n')
    out = []
    for i, ln in enumerate(lines):
        if TAG2.search(ln) and i >= len(lines) - 2 and len(re.sub(r'\s+', '', TAG2.sub('', ln))) < 30:
            continue
        out.append(ln)
    return '\n'.join(out).rstrip()

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select id,resource_id,seq,stem,analysis from questions where pickable=1 and "
    "(stem like '%版）%' or analysis like '%版）%' or stem like '%版)%' or analysis like '%版)%')"))
print('候选 %d' % len(rows))

plan = []
for r in rows:
    s, a = r['stem'] or '', r['analysis'] or ''
    s2, a2 = cut(s), cut(a)
    if s2 != s or a2 != a:
        plan.append((r, s2, a2))
print('可削尾：%d 题' % len(plan))
for r, s2, a2 in plan[:5]:
    print('  #%d 卷%d' % (r['id'], r['resource_id']))
    print('    tail:', repr((r['stem'] or '')[-70:]))
    print('    ->  :', repr(s2[-70:]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '原尾部', '削后'])
    for r, s2, a2 in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], (r['stem'] or '')[-60:], s2[-60:]])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, s2, a2 in plan:
    c.execute('update questions set stem=?, analysis=? where id=?', (s2, a2, r['id']))
c.commit()
print('已处理 %d 题' % len(plan))
c.close()
