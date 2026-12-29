# -*- coding: utf-8 -*-
r"""fix_frac_dash.py —— 运算符前无操作数（分式被抽空的另一形态）

形态：化简： - = _______．        ← 减号前面本该有个分式，被抽没了
      x - y  y - x              ← 分母碎片被甩到下一行
判据：题干含 化简/求值/计算，且出现「：- =」「：+ =」这类运算符紧跟在冒号后，
     或「- = ．」「+ = ．」这种运算符直连等号且后面只有填空位。
处置：出池（原式是矢量，无法还原；这类题的答案通常也是错的）。
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\运算符缺操作数_20261205.csv'
APPLY = '--apply' in sys.argv

KW = re.compile(r'化简|求值|计算')
P1 = re.compile(r'[：:]\s*[-+×÷]\s*=')
P2 = re.compile(r'(?<![0-9A-Za-z）)])\s[-+×÷]\s*=\s*(?:[．。_＿]|$)', re.M)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,r.subject,q.stem,q.answer from questions q "
    "join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理') and "
    "q.qtype in ('solve','fill','choice')"))
print('可算题 %d' % len(rows))

hits = []
for r in rows:
    s = r['stem'] or ''
    if len(s) > 300 or '√' in s or '【IMG' in s:
        continue
    if not KW.search(s):
        continue
    if P1.search(s) or P2.search(s):
        hits.append(r)

print('命中 %d 题 / %d 卷' % (len(hits), len(set(r['resource_id'] for r in hits))))
for r in hits[:10]:
    print('  #%d 卷%d %s' % (r['id'], r['resource_id'], r['subject']))
    print('    %r' % (r['stem'] or '')[:130])
    print('    ans=%r' % ((r['answer'] or '')[:40]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '题干前 150 字', '答案'])
    for r in hits:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'],
                    (r['stem'] or '')[:150], (r['answer'] or '')[:40]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r in hits:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('已出池 %d 题' % len(hits))
c.close()
