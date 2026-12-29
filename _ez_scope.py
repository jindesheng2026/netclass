# -*- coding: utf-8 -*-
"""评估 D252 影响面：随机样本中命中的题数与占比"""
import sys, os, re, random
sys.path.insert(0, r'E:\jin\netclass')
import db, app

IMG = re.compile(r'【IMG:([^】]+)】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()

small = [r for r in rows if 1 <= len(IMG.findall(r[2] or '')) <= 3]
print('题干图数 1~3 的池内题', len(small))

random.seed(2026)
sample = random.sample(small, 600)
hit = []
for qid, rid, st in sample:
    names = IMG.findall(st or '')
    ok = False
    for n in names:
        fn = app._media_name(n) if hasattr(app, '_media_name') else n
        try:
            pw, ph = app._img_px(rid, fn)
        except Exception:
            continue
        if pw and ph and pw >= 1500 and ph >= 400 and ph / float(pw) <= 0.70:
            ok = True
            break
    if ok:
        hit.append((qid, rid, st))
print('600 样本命中', len(hit), '≈%.1f%%' % (100.0 * len(hit) / 600))
print('推算全库 ≈%d 题' % int(len(small) * len(hit) / 600.0))
for qid, rid, st in hit[:6]:
    print('qid=%s rid=%s | %s' % (qid, rid, (st or '').replace('\n', ' ')[:80]))
