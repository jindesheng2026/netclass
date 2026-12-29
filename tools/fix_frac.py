# -*- coding: utf-8 -*-
r"""fix_frac.py —— 代数式空位出池（单题 + 热点卷整卷）

单题：pickable=0
卷内命中 >=3 题：整卷出池 + pool_block(reason='qc:formula_lost', level='Q')
默认 dry-run。
"""
import sqlite3, re, sys

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv

H1 = re.compile(r'(?:化简|求值)[^。；\n]{0,14}?[：:]\s*[，,]')
H2 = re.compile(r'化简[^。；\n]{0,8}?[，,]\s*(?:其中|再从|然后|再选)')
H3 = re.compile(r'原式[^。；\n]{0,6}?[，,]\s*(?:其中|再从|然后)')
FRAG = re.compile(r'^[\d\s\.\-+×÷=／/()（）\[\]a-zA-Z²³⁴⁰¹⁵⁶⁷⁸⁹]+$')
OP = re.compile(r'[\d+\-×÷=/]')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,r.subject,q.stem from questions q "
    "join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理','化学') "
    "and q.qtype in ('solve','fill','choice')"))

hits = []
for r in rows:
    s = r['stem'] or ''
    if len(s) < 15 or not (H1.search(s) or H2.search(s) or H3.search(s)):
        continue
    lines = [x.strip() for x in s.split('\n') if x.strip()]
    frag = [x for x in lines if len(x) <= 20 and FRAG.match(x) and OP.search(x)
            and not re.search(r'[\u4e00-\u9fa5]', x)]
    hits.append(r)

byres = {}
for r in hits:
    byres.setdefault(r['resource_id'], []).append(r['id'])
full = {k: v for k, v in byres.items() if len(v) >= 3}
print('命中 %d 题 / %d 卷；整卷处置 %d 卷（%d 题）'
      % (len(hits), len(byres), len(full), sum(len(v) for v in full.values())))

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

n = 0
for r in hits:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
    n += 1
for rid, ids in full.items():
    c.execute("insert or replace into pool_block(rid,level,reason,added,note,active) "
              "values(?,?,?,datetime('now'),'代数式空位',1)",
              (rid, 'Q', 'qc:formula_lost'))
    n += c.execute('update questions set pickable=0 where resource_id=?', (rid,)).rowcount
c.commit()
print('已处置 %d 题，整卷 %d 份' % (n, len(full)))
c.close()
