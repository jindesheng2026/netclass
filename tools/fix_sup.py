# -*- coding: utf-8 -*-
r"""fix_sup.py —— 计算题指数/幂记号丢失修复（stem + analysis + answer）

规则（数学/物理）：
  U1  cm2/cm3/dm2/dm3/mm2/mm3   -> cm²/cm³…
  U2  4m2 / 30m3（数字后 m）     -> m²/m³
  U3  7分米2厘米 不动（那是「7分米 + 2厘米」）；只改「米3」后接标点/空格/结尾的
  P1  10 3 / 1.0×l0 3           -> 10³（l 当 1）
  X1  小写字母后跟 2/3（无 ^）   -> x²/a³（化学不做，避免 H2O 下标被改）
化学：只做 U1/U2/P1，不做 X1。
默认 dry-run。
"""
import sqlite3, re, sys, csv, json

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\指数修复_20261205.csv'
APPLY = '--apply' in sys.argv

SUP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
       '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹'}

U1 = re.compile(r'(?<![A-Za-z])(cm|dm|mm)([23])(?![0-9A-Za-z])')
U2 = re.compile(r'(?<=[0-9）)])([mM])([23])(?![0-9A-Za-z])')
U3 = re.compile(r'(?<=[0-9])(米|厘米|分米|毫米)([23])(?=[，。；、）\s]|$)')
P1 = re.compile(r'(?<![0-9])1\s*0\s+([2-9])(?![0-9])')
P2 = re.compile(r'l\s*0\s*([2-9])(?![0-9])')
X1 = re.compile(r'(?<![0-9A-Za-z_])([a-z])([23])(?![0-9A-Za-z_])')

def sup(m, g=2):
    return m.group(1) + SUP.get(m.group(g), m.group(g))

def conv(text, ischem):
    if not text:
        return text
    t = text
    t = U1.sub(lambda m: m.group(1) + SUP[m.group(2)], t)
    t = U2.sub(lambda m: m.group(1) + SUP[m.group(2)], t)
    t = U3.sub(lambda m: m.group(1) + SUP[m.group(2)], t)
    t = P1.sub(lambda m: '10' + SUP[m.group(1)], t)
    t = P2.sub(lambda m: '10' + SUP[m.group(1)], t)
    # X1（小写字母+2/3）不做：l2/k2/v1/p2 是下标编号，改成上标会错，已证伪
    return t

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,q.qtype,r.subject,q.stem,q.analysis,q.answer "
    "from questions q join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理','化学') and q.qtype in ('solve','fill','choice')"))
print('可算题 %d' % len(rows))

plan = []
for r in rows:
    ischem = (r['subject'] == '化学')
    s2 = conv(r['stem'] or '', ischem)
    a2 = conv(r['analysis'] or '', ischem)
    w2 = conv(r['answer'] or '', ischem)
    if (s2, a2, w2) != (r['stem'] or '', r['analysis'] or '', r['answer'] or ''):
        plan.append((r, s2, a2, w2))

from collections import Counter
print('需修 %d 题' % len(plan))
print('  科目分布：', dict(Counter(p[0]['subject'] for p in plan)))

print('\n--- 抽样 12（仅题干有变化）---')
shown=0
for r, s2, a2, w2 in plan:
    if s2 == (r['stem'] or ''): continue
    print('  #%d 卷%d %s' % (r['id'], r['resource_id'], r['subject']))
    print('    前:', repr((r['stem'] or '')[:120]))
    print('    后:', repr(s2[:120]))
    shown+=1
    if shown>=12: break

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '类型', '原题干', '新题干'])
    for r, s2, a2, w2 in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], r['qtype'],
                    (r['stem'] or '')[:180], s2[:180]])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, s2, a2, w2 in plan:
    c.execute('update questions set stem=?, analysis=?, answer=? where id=?', (s2, a2, w2, r['id']))
c.commit()
print('已修 %d 题' % len(plan))
c.close()
