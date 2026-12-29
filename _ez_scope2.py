# -*- coding: utf-8 -*-
"""带 formula 判据的影响面统计"""
import sys, re, random
sys.path.insert(0, r'E:\jin\netclass')
import db, app

IMG = re.compile(r'【IMG:([^】]+)】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select id,resource_id,stem,pickable from questions where pickable=1 and stem like '%【IMG:%'").fetchall()

small = [r for r in rows if 1 <= len(IMG.findall(r[2] or '')) <= 3]
random.seed(31)
sample = random.sample(small, 800)
hit = []
for qid, rid, st, pk in sample:
    for n in IMG.findall(st or ''):
        try:
            pw, ph = app._img_px(rid, n)
            fm = app._wmf_is_formula(rid, n)
        except Exception:
            continue
        if pw and ph and pw >= 1500 and ph >= 400 and ph / float(pw) <= 0.70 and fm:
            hit.append((qid, rid, n, pw, ph))
            break
print('样本', len(small), '抽出 800；命中（位图条件+formula）', len(hit), '≈%.1f%%' % (100.0 * len(hit) / 800))
print('推算全库 ≈%d 题' % int(len(small) * len(hit) / 800.0))
for h in hit[:8]:
    print(h)
