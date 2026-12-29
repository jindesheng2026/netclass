# -*- coding: utf-8 -*-
"""从 _qedge_bak 重建出池清单（dry 二次运行会覆盖成空，同 §81 的坑）。"""
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')

def hit(stem, seq):
    num = int(str(seq).strip() or 0)
    lines = (stem or '').split('\n')
    for idx, ln in enumerate(lines):
        if idx == 0:
            continue
        s = ln.strip()
        m = QNO.match(s)
        if not m:
            continue
        n2 = int(m.group(1)); body = m.group(2)
        if len(body) < 18 or len(s) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if not (n2 < num or n2 - num >= 50):
            continue
        if SRC.search(body) or START.match(body):
            return n2, s[:70]
    return None

with db.db() as c:
    rows = c.execute('select b.qid,b.rid,b.stem,b.pickable,'
                     '  (select seq from questions q where q.id=b.qid) from _qedge_bak b order by b.qid').fetchall()
out = r'E:\jin\netclass\data\export\题干串题_出池清单_20261213.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', '题干长度', '内嵌题号', '内嵌行'])
    for qid, rid, stem, pick, seq in rows:
        h = hit(stem, seq or 0)
        w.writerow([qid, rid, seq, len(stem or ''), h[0] if h else '',
                    (h[1] if h else '').replace('\ufffd', '?')])
print('重建 %d 行 -> %s' % (len(rows), out))
