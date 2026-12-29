# -*- coding: utf-8 -*-
r"""fix_formula_lost.py —— 整卷公式层塌陷（根号/分式全丢）的卷出池

判定（逐卷）：
  卷内题数 >= 5
  命中题 = 题干含「根号|二次根式|化简|算术平方根」且不含 √、不含【IMG/【FIG
  命中题 >= 5 且 占卷内题数 >= 50%
  且命中题 has_answer=1 占比 >= 50%（说明本来是有效库存，正在出坏题）
处置：全部题 pickable=0，卷进 pool_block(reason='qc:formula_lost')
默认 dry-run。
"""
import sqlite3, re, sys, csv, collections

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\整卷公式塌陷_20261205.csv'
APPLY = '--apply' in sys.argv

KW = re.compile(r'根号|二次根式|算术平方根|开平方')
SOFT = re.compile(r'化简')
VOL_RF = re.compile(r'二次根式|根式|算术平方根|平方根|开平方|根号')
ref = re.compile(r'【(?:IMG|FIG):')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

volname = {r['id']: (r['name'] or '') for r in c.execute('select id,name from resources')}
vol = collections.defaultdict(lambda: {'n': 0, 'bad': 0, 'ans': 0})
for r in c.execute("select resource_id,stem,has_answer from questions where pickable=1"):
    rid = r['resource_id']
    d = vol[rid]
    d['n'] += 1
    s = r['stem'] or ''
    strong = bool(KW.search(s))
    weak = bool(SOFT.search(s)) and bool(VOL_RF.search(volname.get(rid, '')))
    if (strong or weak) and '√' not in s and not ref.search(s):
        d['bad'] += 1
        if r['has_answer']:
            d['ans'] += 1

hits = []
for rid, d in vol.items():
    if d['n'] < 5 or d['bad'] < 5:
        continue
    if d['bad'] / d['n'] < 0.4:
        continue
    if d['ans'] / max(d['bad'], 1) < 0.4:
        continue
    hits.append((rid, d['n'], d['bad'], d['ans']))

info = {}
for rid in [h[0] for h in hits]:
    r = c.execute('select name,subject,grade,quality,parse_status from resources where id=?', (rid,)).fetchone()
    info[rid] = r

print('整卷公式塌陷：%d 卷，涉及 %d 题' % (len(hits), sum(h[1] for h in hits)))
for rid, n, bad, ans in sorted(hits, key=lambda x: -x[1])[:15]:
    r = info.get(rid)
    print('  卷%-7d %2d题 坏%2d 有答案%2d q=%-4s %s %s %s' % (
        rid, n, bad, ans, r['quality'], r['subject'], r['grade'], (r['name'] or '')[:34]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['卷id', '卷名', '科目', '年级', '题数', '根号丢失题', '其中有答案', 'quality'])
    for rid, n, bad, ans in sorted(hits, key=lambda x: -x[2]):
        r = info.get(rid)
        w.writerow([rid, r['name'], r['subject'], r['grade'], n, bad, ans, r['quality']])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run，未改动。加 --apply 出池。')
    c.close()
    sys.exit()

for rid, *_ in hits:
    c.execute('update questions set pickable=0 where resource_id=?', (rid,))
    if not c.execute("select 1 from pool_block where rid=? and coalesce(active,1)=1", (rid,)).fetchone():
        c.execute("insert into pool_block(rid,level,reason,active) values(?,?,?,1)", (rid, 'B', 'qc:formula_lost'))
c.commit()
print('已出池 %d 卷' % len(hits))
c.close()
