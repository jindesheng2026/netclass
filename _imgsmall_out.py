# -*- coding: utf-8 -*-
"""图太小/公式碎片化：保守档出池（stem 内联 IMG>=10 且 汉字<30 且 去图后剩余<40 字）
--dry 只出清单，--apply 写库（备份 _imgsmall_out_bak）"""
import os, sys, json, re, random, sqlite3, datetime, csv
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
HAN = re.compile(u'[\u4e00-\u9fff]')
IMG = re.compile(u'【IMG:([^】]+)】')
APPLY = '--apply' in sys.argv
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')

rows = conn.execute("select id,resource_id,seq,stem,options,answer,images,qtype,pickable from questions where pickable=1").fetchall()
cand = []
for qid, rid, seq, stem, opts, ans, js, qt, pk in rows:
    ns = len(IMG.findall(stem or ''))
    if ns < 10:
        continue
    h = len(HAN.findall(stem or ''))
    if h >= 30:
        continue
    rest = IMG.sub('', stem or '')
    rest = re.sub(u'[\s，。、；：（）()？?！!．.\-—+*/=%$v]', '', rest)
    if len(rest) >= 40:
        continue
    cand.append(dict(qid=qid, rid=rid, seq=seq, nimg=ns, han=h, rest=len(rest),
                     stem=stem or '', options=opts or '', answer=ans or '', images=js or '[]', qtype=qt or ''))
print('保守档候选', len(cand), '涉卷', len(set(c['rid'] for c in cand)))
print('  内联图数分布:', end=' ')
b = {}
for c in cand:
    k = '10-14' if c['nimg'] < 15 else ('15-19' if c['nimg'] < 20 else ('20-29' if c['nimg'] < 30 else '30+'))
    b[k] = b.get(k, 0) + 1
print(b)

OUT = os.path.join(BASE, 'data', 'export', '公式碎片化出池_保守档_20261212.csv')
w = csv.DictWriter(open(OUT, 'w', encoding='utf-8-sig', newline=''), fieldnames=list(cand[0].keys()))
w.writeheader(); w.writerows(cand)
print('->', OUT)

if APPLY:
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn.execute("""CREATE TABLE IF NOT EXISTS _imgsmall_out_bak(
        qid INTEGER PRIMARY KEY, rid INTEGER, seq INTEGER, nimg INTEGER, han INTEGER,
        stem TEXT, options TEXT, answer TEXT, images TEXT, tag TEXT, at TEXT)""")
    n = 0
    for c in cand:
        conn.execute("INSERT OR REPLACE INTO _imgsmall_out_bak VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                     (c['qid'], c['rid'], c['seq'], c['nimg'], c['han'], c['stem'], c['options'],
                      c['answer'], c['images'], 'imgsmall', now))
        conn.execute("UPDATE questions SET pickable=0 WHERE id=?", (c['qid'],))
        conn.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                     "VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET "
                     "sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,active=1",
                     (c['qid'], c['rid'], 'formula_img_pile', 2,
                      'stem 内联公式碎片图 %d 张/汉字 %d' % (c['nimg'], c['han']), now, 'imgsmall'))
        n += 1
    conn.commit()
    print('已出池', n, '池', conn.execute("select count(*) from questions where pickable=1").fetchone()[0])
