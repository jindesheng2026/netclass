# -*- coding: utf-8 -*-
"""D255 存量子题：题干内嵌「另一题开头」→ 在该行截断保留前半（纯文本层，可回滚）。
用法：python _qedge_fix.py            # dry，只出清单
      python _qedge_fix.py apply      # 写库（备份 _qedge_bak）
"""
import sys, re, csv, os
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')

def find_cut(stem, seq):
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
        n2 = int(m.group(1))
        body = m.group(2)
        if len(body) < 18 or len(s) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if not (n2 < num or n2 - num >= 50):
            continue
        if SRC.search(body) or START.match(body):
            head = '\n'.join(lines[:idx]).strip()
            if len(head) < 12:
                return None
            return idx, head, n2, s[:60]
    return None

rows = []
with db.db() as c:
    cur = c.execute("select q.id,q.resource_id,q.seq,q.stem,q.pickable from questions q "
                    "join resources r on r.id=q.resource_id "
                    "where r.subject like '%数学%' and q.pickable=1 and length(q.stem)>40")
    for qid, rid, seq, stem, pick in cur:
        h = find_cut(stem, seq)
        if h:
            idx, head, n2, ln = h
            rows.append((qid, rid, seq, len(stem), len(head), n2, ln, head))

print('池内串题 %d 条' % len(rows))
if not rows:
    raise SystemExit
lens = sorted(r[4] for r in rows)
print('截后长度 10/50/90 分位: %d/%d/%d' % (lens[len(lens)//10], lens[len(lens)//2], lens[len(lens)*9//10]))
print('<20 字 %d 条' % sum(1 for x in lens if x < 20))
out = r'E:\jin\netclass\data\export\题干串题_截断清单_20261213.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', '原长度', '截后长度', '内嵌题号', '内嵌行'])
    for qid, rid, seq, L, L2, n2, ln, head in rows:
        w.writerow([qid, rid, seq, L, L2, n2, ln.replace('\ufffd', '?')])
print('清单:', out)

print('\n前 8 条截断对照:')
for qid, rid, seq, L, L2, n2, ln, head in rows[:8]:
    print('  q%s rid=%s seq=%s %d→%d字' % (qid, rid, seq, L, L2))
    print('    截后尾: …%s' % head.replace('\n', ' ')[-50:])
    print('    截掉行: %s' % ln.replace('\n', ' ')[:70])

if APPLY:
    with db.db() as c:
        c.execute('drop table if exists _qedge_bak')
        c.execute('create table _qedge_bak as select id as qid, stem, pickable from questions where 0')
        for qid, rid, seq, L, L2, n2, ln, head in rows:
            c.execute('insert into _qedge_bak select id, stem, pickable from questions where id=?', [qid])
            c.execute('update questions set stem=? where id=?', [head, qid])
        c.commit()
        n = c.execute('select count(*) n from _qedge_bak').fetchone()[0]
    print('\n已写库 %d 条，备份 _qedge_bak %d 行' % (len(rows), n))
