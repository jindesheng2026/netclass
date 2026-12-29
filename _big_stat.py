# -*- coding: utf-8 -*-
"""统计 661 档被排除掉的图：w>=400,h>=300,w/h>=3，且 h 不在公式行高集合（会被 638 先拦）"""
import sys, json, collections
sys.path.insert(0, r'E:\jin\netclass')
import app, db

HSET = (416, 448, 480, 512, 544, 576, 608, 640, 672)
PAT = '%,%,%,%,%,%,%'

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rows = c.execute("select id,resource_id,stem,images from questions where pickable=1 and images like ?", (PAT,)).fetchall()
        tot_img = 0
        real_img = 0
        qs = set()
        cc = collections.Counter()
        for qid, rid, stem, imgs in rows:
            try:
                fns = json.loads(imgs or '[]')
            except Exception:
                continue
            if len(fns) <= 6:
                continue
            for fn in fns:
                if '【IMG:%s】' % fn not in (stem or ''):
                    continue
                w, h = app._img_px(rid, fn)
                if w >= 400 and h >= 300 and w / float(h or 1) >= 3.0:
                    tot_img += 1
                    if h not in HSET:
                        real_img += 1
                        qs.add(qid)
                        cc['h<400' if h < 400 else ('h 400-700' if h < 700 else 'h>=700')] += 1
        print('w/h>=3 且 400×300 的图:', tot_img)
        print('其中 h 不在公式行高集合（真被 661 撑过）:', real_img, '涉及题', len(qs))
        print('h 分布:', dict(cc))
        # 这些被排除后落到哪一档
        print('\n落点自检（抽样 20 张）：')
        n = 0
        for qid, rid, stem, imgs in rows:
            if qid not in qs:
                continue
            h = str(app.render_q(stem or '', rid, opt=False))
            print('   #%s 仍出 280px 的图数 %d' % (qid, h.count('18em,280px')))
            n += 1
            if n >= 8:
                break
