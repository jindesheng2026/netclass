# -*- coding: utf-8 -*-
r"""fix_pow.py —— 幂次语境下的指数补上标

判据：题干/选项/答案/解析含 因式分解|分解因式|多项式|整式|完全平方|平方差|一元二次|
      二次函数|单项式 之一，且不含 数列|等差|等比|二项式 语境。
命中后**整题四个字段一起转**（不能只转一半，否则同一题里 `(ab)² = a2b2` 两种写法并存）。

转换：`)2`→`)²`、`)3`→`)³`（括号内非空白才转）；`x2`→`x²`、`a2`→`a²` 等。
"""
import sqlite3, re, json, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\指数修复_20261205.csv'
APPLY = '--apply' in sys.argv

BAD = re.compile(r'数列|等差|等比|通项|前 ?n ?项|二项式|展开式中第|项系数')
CTX = re.compile(r'因式分解|分解因式|多项式|整式|完全平方|平方差|一元二次|二次函数|单项式')
# 「)2」只能是紧贴的（只许空格/制表符，不许换行），且括号内必须有字母：
# 「(1)2x」是题号后接系数、「(2x−2)\n2x−2」是换行断开，都不是平方。
PAREN = re.compile(r'\(([^()]{1,24})\)[ \t]?([23])(?![0-9])')
HAS_LETTER = re.compile(r'[A-Za-z]')
# 字母后跟 2/3 就是幂：前面允许是字母（ab3 = a·b³）、数字（3x2）或符号。
# 唯一的例外是函数名后接的是下标/参数（log2、sin2），单独挡掉。
POW = re.compile(r'([xyzabmnXYZABMN])([23])(?![0-9])')
FUNC = re.compile(r'(?:log|lg|ln|sin|cos|tan|cot|max|min|arc)$')
SUP = {'2': '²', '3': '³'}


def _paren(m):
    inner = m.group(1)
    if not HAS_LETTER.search(inner):
        return m.group(0)          # (1)2x、(3)3 这类是题号，不是幂
    return '(%s)%s' % (inner, SUP[m.group(2)])


def _pow(m):
    if FUNC.search(m.string[:m.start()]):
        return m.group(0)
    return m.group(1) + SUP[m.group(2)]


def conv(txt, ctx):
    if not txt:
        return txt
    t = PAREN.sub(_paren, txt)
    if ctx:
        t = POW.sub(_pow, t)
    return t


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1 and r.subject='数学'").fetchall()

hit = []
for r in rows:
    txt = (r['stem'] or '') + ' ' + (r['options'] or '') + ' ' + (r['answer'] or '') + ' ' + (r['analysis'] or '')
    if BAD.search(txt) or not CTX.search(txt):
        continue
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        opts = []
    ns = conv(r['stem'] or '', True)
    no = [conv(o, True) for o in opts]
    na = conv(r['answer'] or '', True)
    nn = conv(r['analysis'] or '', True)
    if (ns, no, na, nn) != (r['stem'], opts, r['answer'], r['analysis']):
        hit.append((r, ns, no, na, nn))

print('需修 %d 题 / %d 卷' % (len(hit), len(set(h[0]['resource_id'] for h in hit))))
for r, s, o, a, an in hit[:6]:
    print('  #%d 卷%d' % (r['id'], r['resource_id']))
    print('    T: %r' % (r['stem'] or '')[:80])
    print('    ->: %r' % s[:80])
    if (r['options'] or '[]') != '[]':
        print('    O: %s' % json.dumps(o, ensure_ascii=False)[:90])

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '题型', '原题干', '新题干', '原选项', '新选项', '原解析', '新解析'])
    for r, s, o, a, an in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['qtype'],
                    (r['stem'] or '')[:200], (s or '')[:200],
                    (r['options'] or '')[:200], json.dumps(o, ensure_ascii=False)[:200],
                    (r['analysis'] or '')[:200], (an or '')[:200]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, s, o, a, an in hit:
    c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',
              (s, json.dumps(o, ensure_ascii=False), a, an, r['id']))
c.commit()
print('已修 %d 题' % len(hit))
c.close()
