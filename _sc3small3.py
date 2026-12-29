# -*- coding: utf-8 -*-
"""窄口径统计：题干含配图提示词 + 图夹在句中 + 836 命中 + 尺寸>=180
提示词：如图 下图 上图 看图 画图 连一连 如图所示 图1 图形
"""
import sys, os, re, time
sys.path.insert(0, r'E:\jin\netclass')
import db, app

LIMIT = None
for a in sys.argv[1:]:
    if a.startswith('--limit='):
        LIMIT = int(a.split('=')[1])

HINT_RE = re.compile(u'如图|下图|上图|看图|画图|连一连|画一画|如图所示|图1|图中')
IMG_RE = app.IMG_RE

n_q = n_all = n_hint = 0
t0 = time.time()
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        cur = c.execute("select q.id,q.resource_id,q.stem,q.options,q.analysis from questions q "
                        "where q.pickable=1 and (q.stem like '%【IMG:%' or q.options like '%【IMG:%' "
                        "or q.analysis like '%【IMG:%')")
        while True:
            batch = cur.fetchmany(2000)
            if not batch:
                break
            for qid, rid, stem, options, analysis in batch:
                n_q += 1
                stem_hint = bool(stem and HINT_RE.search(stem))
                for txt in (stem, options, analysis):
                    if not txt or '【IMG:' not in txt:
                        continue
                    for m in IMG_RE.finditer(txt):
                        fn = m.group(1)
                        before = txt[:m.start()].rstrip()
                        after = txt[m.end():].lstrip()
                        if not before or not after:
                            continue
                        w, h = app._img_px(rid, fn)
                        if not (0 < w <= 400 and 0 < h <= 400):
                            continue
                        if not (0.55 <= h / float(w) <= 1.8):
                            continue
                        if max(w, h) < 180 or min(w, h) < 100:
                            continue
                        segs, ratio = app._img_ink(rid, fn)
                        if segs <= 1 and ratio >= 0.12:
                            n_all += 1
                            if stem_hint:
                                n_hint += 1
                if LIMIT and n_q >= LIMIT:
                    break
            if LIMIT and n_q >= LIMIT:
                break

print('题数 %d，宽口径命中图 %d，窄口径(题干含提示词) %d，耗时 %.1fs'
      % (n_q, n_all, n_hint, time.time() - t0))
if n_q:
    print('外推全库(347,074 含图题): 宽 %.0f，窄 %.0f' % (n_all / n_q * 347074, n_hint / n_q * 347074))
