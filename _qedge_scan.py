# -*- coding: utf-8 -*-
"""全库扫「题干内含另一题开头（串题）」规模：库内 stem 直接跑切块判据。"""
import sys, re, csv, time
sys.path.insert(0, r'E:\jin\netclass')
import db, parser

QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')

def hit(stem, num):
    ne = [x.strip() for x in (stem or '').split('\n') if x.strip()]
    if len(ne) < 2:
        return None
    for ln in ne[1:]:
        m = QNO.match(ln)
        if not m:
            continue
        n2 = int(m.group(1))
        body = m.group(2)
        if len(body) < 18 or len(ln) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if not (n2 < num or n2 - num >= 50):
            continue
        if SRC.search(body) or START.match(body):
            return (n2, ln[:70])
    return None

rows = []
t0 = time.time()
with db.db() as c:
    cur = c.execute("select q.id,q.resource_id,q.seq,q.stem,q.pickable from questions q "
                    "join resources r on r.id=q.resource_id "
                    "where r.subject like '%数学%' and length(q.stem)>40")
    n = 0
    for qid, rid, seq, stem, pick in cur:
        n += 1
        try:
            num = int(str(seq).strip() or 0)
        except Exception:
            num = 0
        h = hit(stem, num)
        if h:
            rows.append([qid, rid, seq, pick, h[0], len(stem), h[1].replace('\ufffd', '?')])
print('扫描 %d 条, 命中 %d 条, 用时 %.1fs' % (n, len(rows), time.time() - t0))
if rows:
    rids = sorted({r[1] for r in rows})
    print('涉及卷 %d 个' % len(rids))
    print('池内 %d 条' % sum(1 for r in rows if r[3]))
    out = r'E:\jin\netclass\data\export\题干串题_全库扫描_20261213.csv'
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['qid', 'rid', 'seq', 'pickable', '内嵌题号', 'stem长度', '内嵌行'])
        for r in rows:
            w.writerow([x.encode('utf-8', 'ignore').decode('utf-8') if isinstance(x, str) else x for x in r])
    print('清单:', out)
    import collections
    print('卷榜(前10):', collections.Counter(r[1] for r in rows).most_common(10))
