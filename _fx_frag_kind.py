# -*- coding: utf-8 -*-
"""碎片分类：U+FFFD / 根号 / 分式数字堆 / 圆圈符号 / 其他"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
CJK = re.compile(u'[\u4e00-\u9fff]')
OP = re.compile(u'[\\d\\+\\-−×÷/^√|()（）＝=．.·²³]')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rids = {r[0] for r in c.execute('SELECT DISTINCT rid FROM _fx_bak_20261212')}
rows = [r for r in c.execute("""SELECT q.id,q.resource_id,q.stem FROM questions q
 WHERE q.pickable=1""") if r['resource_id'] in rids]
print('在池题', len(rows))

def lastline(s):
    ls = [l for l in (s or u'').split(u'\n') if l.strip()]
    return ls[-1] if ls else u''

kind = collections.Counter(); samples = collections.defaultdict(list)
for r in rows:
    s = r['stem'] or u''
    lines = [l for l in s.split(u'\n') if l.strip()]
    if not lines:
        continue
    last = IMG.sub(u'', lines[-1]).strip()
    if not last or len(last) > 40:
        continue
    if len(CJK.findall(last)) / float(len(last)) >= 0.35:
        continue
    # 到这里算「指标碎片」
    if '\ufffd' in last:
        k = 'U+FFFD 乱码'
    elif '⊙' in last and len(last) <= 6:
        k = '⊙ 孤立'
    elif re.search(u'计算|化简|求值', s) and re.match(u'^[\\d\\+\-−×÷/^√()＝=． ]+$', last):
        k = '分式/根号数字堆'
    elif last in ('3', '2', '3 2', '2 3'):
        k = '根号指数孤立'
    elif re.search(u'【IMG', lines[-1]):
        k = '末行是图片'
    else:
        k = '其他'
    kind[k] += 1
    if len(samples[k]) < 6:
        samples[k].append((r['id'], r['resource_id'], re.sub('\n', '|', s)[:110]))

print()
for k, n in kind.most_common():
    print('%-12s %6d  (%.1f%%)' % (k, n, 100.0 * n / max(1, sum(kind.values()))))
print()
for k, lst in samples.items():
    print('===', k)
    for x in lst:
        print('  q=%s rid=%s %r' % (x[0], x[1], x[2]))
