# -*- coding: utf-8 -*-
"""把「真缺图」40 条写进 quality_flags（flag=img_missing, sev=2）"""
import csv, os, sqlite3, collections, time

ROOT = r'E:\jin\netclass'
CSV = os.path.join(ROOT, 'data', 'export', '缺图_真缺_20261208_175543.csv')

rows = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append((int(r['qid']), int(r['rid']), r['字段'], r['文件名']))
print('真缺条目', len(rows), '涉及题', len(set(x[0] for x in rows)))

con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
by_q = collections.defaultdict(list)
for qid, rid, field, fn in rows:
    by_q[(qid, rid)].append('%s:%s' % (field, fn))
now = time.strftime('%Y-%m-%d %H:%M:%S')
for (qid, rid), det in by_q.items():
    con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                   VALUES (?,?,?,?,?,?,?,1)
                   ON CONFLICT(qid,flag) DO UPDATE SET
                     sev=excluded.sev, detail=excluded.detail,
                     detected_at=excluded.detected_at, source=excluded.source, active=1""",
                (qid, rid, 'img_missing', 2, ';'.join(det)[:300], now, 'imgmiss'))
con.commit()
n = con.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='img_missing' AND active=1").fetchone()[0]
print('img_missing 已写', len(by_q), '题；库内合计', n)
