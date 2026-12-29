# -*- coding: utf-8 -*-
r"""fix_verhdr.py —— 题干/解析里混入「（解析版）（学生版）」页眉行

判据：整行含版本标签，且该行去标签后长度 < 30（真页眉都很短）
      「主题二讲义 专题08力（解析版）」→ 命中
      「…详见解析版第 3 页的说明…」→ 不命中（长句）
处置：删该行；删后题干 < 10 字 -> 出池，解析删空 -> 置 ''。
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\版本页眉混入_20261205.csv'
APPLY = '--apply' in sys.argv

TAG = re.compile(r'[（(]\s*(?:解析版|学生版|原卷版|教师版|答案版|空白版)\s*[)）]')
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

def clean(text):
    """删掉命中的整行，返回 (新文本, 删了几行)"""
    if not text:
        return text, 0
    out, n = [], 0
    for ln in text.split('\n'):
        if TAG.search(ln) and len(re.sub(r'\s+', '', TAG.sub('', ln))) < 30:
            n += 1
            continue
        out.append(ln)
    return '\n'.join(out), n

rows = list(c.execute(
    "select id,resource_id,seq,qtype,stem,analysis,pickable,has_answer from questions "
    "where pickable=1 and (stem like '%版）%' or stem like '%版)%' or "
    "analysis like '%版）%' or analysis like '%版)%')"))
print('候选 %d 题' % len(rows))

plan = []
s_hit = a_hit = 0
for r in rows:
    s2, ns = clean(r['stem'] or '')
    a2, na = clean(r['analysis'] or '')
    if not ns and not na:
        continue
    s_hit += 1 if ns else 0
    a_hit += 1 if na else 0
    short = len(re.sub(r'\s+', '', s2)) < 10
    plan.append((r, s2, a2, ns, na, short))

print('  题干命中 %d 题 / 解析命中 %d 题' % (s_hit, a_hit))
print('  其中题干删后 <10 字（需出池）：%d 题' % sum(1 for p in plan if p[5]))
for p in plan[:5]:
    r, s2, a2, ns, na, short = p
    print('  #%d 卷%d 删行 stem=%d ana=%d %s' % (r['id'], r['resource_id'], ns, na, '【出池】' if short else ''))
    print('     stem 前:', repr((r['stem'] or '')[:60]))
    print('     -> 后 :', repr(s2[:60]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '删题干行', '删解析行', '处置', '新题干'])
    for r, s2, a2, ns, na, short in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], ns, na,
                    '出池' if short else '清洗', s2[:120]])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run，未改动。加 --apply 执行。')
    c.close(); sys.exit()

n = 0
for r, s2, a2, ns, na, short in plan:
    if short:
        c.execute('update questions set pickable=0 where id=?', (r['id'],))
    else:
        c.execute('update questions set stem=?, analysis=? where id=?', (s2, a2, r['id']))
    n += 1
c.commit()
print('已处理 %d 题' % n)
c.close()
