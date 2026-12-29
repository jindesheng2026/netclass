# -*- coding: utf-8 -*-
"""125 条跨页串图候选：全量目视后 0 条真串图，落 shared_fig 提示标记（只留痕不动图）+ 台账补结论列"""
import os, csv, sqlite3, datetime
BASE = r"E:\jin\netclass"
SRC = os.path.join(BASE, "data", "export", "跨页串图清单_20261212.csv")
OUT = os.path.join(BASE, "data", "export", "跨页串图_全量目视台账_20261212.csv")
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
rows = [r for r in rows if (r.get('qid') or '').strip()]

VERDICT = {
    '1937966': u'定位失败(locate=None)，非串图',
    '1948047': u'定位失败(locate=None)，非串图',
    '2206104': u'裁块过窄漏图，图属本题，非串图',
    '850215': u'裁块含上一题尾部，图属本题，非串图',
}
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
n = 0
for r in rows:
    qid, rid = int(r['qid']), int(r['rid'])
    v = VERDICT.get(str(qid), u'题组共用图/题干图，图在本题区域内')
    conn.execute(
        "insert into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
        "values(?,?,?,?,?,?,?,1) on conflict(qid,flag) do update set "
        "rid=excluded.rid, sev=excluded.sev, detail=excluded.detail, "
        "detected_at=excluded.detected_at, source=excluded.source, active=1",
        (qid, rid, 'shared_fig', 0, v, now, 'imgcross'))
    n += 1
    r['目视结论'] = v
conn.commit()
print('标记 shared_fig', n)
w = csv.DictWriter(open(OUT, 'w', encoding='utf-8-sig', newline=''), fieldnames=list(rows[0].keys()))
w.writeheader()
w.writerows(rows)
print('->', OUT)
print('pool', conn.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('shared_fig', conn.execute("select count(*) from quality_flags where flag='shared_fig' and active=1").fetchone()[0])
