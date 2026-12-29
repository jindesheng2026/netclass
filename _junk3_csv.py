# -*- coding: utf-8 -*-
"""从 _stem_junk_bak3 重建增量清单（dry 二次运行会覆盖成空，同 §81 的坑）。"""
import sys, csv
sys.path.insert(0, r'E:\jin\netclass')
import db, stemjunk

def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

with db.db() as c:
    rows = c.execute('select b.rid,b.qid,(select seq from questions q where q.id=b.qid),'
                     '  (select pickable from questions q where q.id=b.qid),b.stem from _stem_junk_bak3 b').fetchall()
    pool = c.execute('select count(*) from questions where pickable=1').fetchone()[0]
out = r'E:\jin\netclass\data\export\题干小节标题_增量_bak3_20261213.csv'
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'qid', 'seq', 'pickable', '删行数', '旧题干', '新题干', '被删行'])
    for rid, qid, seq, pick, stem in rows:
        nk, dl = stemjunk.scan(stem)
        w.writerow([rid, qid, seq, pick, len(dl), clean(stem), clean(nk), clean('\n'.join(dl))])
print('重建 %d 行 -> %s；池内 %d' % (len(rows), out, pool))
