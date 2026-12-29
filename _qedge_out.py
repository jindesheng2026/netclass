# -*- coding: utf-8 -*-
"""D255 存量串题出池：题干内嵌「另一题开头」，切块边界已坏、前半不可信 → pickable=0。
用法：python _qedge_out.py          # dry
      python _qedge_out.py apply    # 写库，备份 _qedge_bak
"""
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')
TAG = u'题干内嵌下一题(切块错位)'

def hit(stem, seq):
    try:
        num = int(str(seq).strip() or 0)
    except Exception:
        num = 0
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
            if len('\n'.join(lines[:idx]).strip()) < 12:
                continue
            return n2, s[:60]
    return None

rows = []
with db.db() as c:
    cur = c.execute("select q.id,q.resource_id,q.seq,q.stem from questions q "
                    "join resources r on r.id=q.resource_id "
                    "where r.subject like '%数学%' and q.pickable=1 and length(q.stem)>40")
    for qid, rid, seq, stem in cur:
        h = hit(stem, seq)
        if h:
            rows.append((qid, rid, seq, len(stem), h[0], h[1]))

print('待出池 %d 条' % len(rows))
out = r'E:\jin\netclass\data\export\题干串题_出池清单_20261213.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', '题干长度', '内嵌题号', '内嵌行'])
    for qid, rid, seq, L, n2, ln in rows:
        w.writerow([qid, rid, seq, L, n2, ln.replace('\ufffd', '?')])
print('清单:', out)
print('涉及卷 %d 个' % len({r[1] for r in rows}))

if APPLY and rows:
    with db.db() as c:
        c.execute('CREATE TABLE IF NOT EXISTS _qedge_bak(qid INTEGER, rid INTEGER, stem TEXT, '
                  'pickable INTEGER, txt_bad TEXT, ts TEXT)')
        for qid, rid, seq, L, n2, ln in rows:
            old = c.execute('select stem,pickable,txt_bad from questions where id=?', (qid,)).fetchone()
            c.execute('insert into _qedge_bak(qid,rid,stem,pickable,txt_bad,ts) values(?,?,?,?,?,datetime("now"))',
                      (qid, rid, old[0], old[1], old[2]))
            c.execute("update questions set pickable=0, txt_bad=? where id=?", (TAG, qid))
        c.commit()
        n_bak = c.execute('select count(*) from _qedge_bak').fetchone()[0]
        n_pool = c.execute('select count(*) from questions where pickable=1').fetchone()[0]
        bad = c.execute("select count(*) from questions where txt_bad=?", (TAG,)).fetchone()[0]
    print('已出池 %d 条；_qedge_bak %d 行；标记写入 %d；池内 %d' % (len(rows), n_bak, bad, n_pool))
