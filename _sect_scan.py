# -*- coding: utf-8 -*-
"""扫存量：题干里出现「整行小节标题」（题型X／考点X／能力提升练／第N讲…）的题，看规模与形态。"""
import sys, re, csv, collections
sys.path.insert(0, r'E:\jin\netclass')
import db, parser

rows = []
with db.db() as c:
    cur = c.execute("select q.id,q.resource_id,q.seq,q.stem,q.pickable from questions q "
                    "join resources r on r.id=q.resource_id "
                    "where r.subject like '%数学%' and length(q.stem)>30")
    for qid, rid, seq, stem, pick in cur:
        lines = [x.strip() for x in (stem or '').split('\n') if x.strip()]
        for ln in lines[1:]:
            if parser._sect_break(ln):
                rows.append((qid, rid, seq, pick, len(lines), ln))
                break

pool = [r for r in rows if r[3]]
print('命中 %d 条（池内 %d，池外 %d），涉及卷 %d' % (len(rows), len(pool), len(rows) - len(pool),
                                                 len({r[1] for r in rows})))
print('判据分布:', collections.Counter(re.sub(u'\\s+', ' ', r[5])[:12].split(u' ')[0] for r in rows).most_common(8))
lens = sorted(len(r[5]) for r in rows)
print('小节标题行长 10/50/90 分位: %d/%d/%d' % (lens[len(lens)//10], lens[len(lens)//2], lens[len(lens)*9//10]))
print('\n抽样 8 条:')
for r in rows[:8]:
    print('  q%s rid=%s seq=%s 池=%s 行=%d | %s' % (r[0], r[1], r[2], r[3], r[4], r[5][:40]))
out = r'E:\jin\netclass\data\export\题干小节标题_扫描_20261213.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', 'pickable', '题干行数', '小节标题行'])
    for qid, rid, seq, pick, nl, ln in rows:
        w.writerow([qid, rid, seq, pick, nl, ln.replace('\ufffd', '?')])
print('清单:', out)
