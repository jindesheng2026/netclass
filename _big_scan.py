# -*- coding: utf-8 -*-
"""扫「一题≥7张图 + 位图宽高比≥3 且 ≥400×300」被 661 档撑到 280px 的题"""
import sys, json, csv, os
sys.path.insert(0, r'E:\jin\netclass')
import app, db

OUT = r'E:\jin\netclass\data\export\图片太大_661档_候选_20261214.csv'
PAT = '%,%,%,%,%,%,%'

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        n7 = c.execute("select count(*) from questions where pickable=1 and images like ?", (PAT,)).fetchone()[0]
        print('一题≥7张图:', n7)
        rows = c.execute("select id,resource_id,qtype,stem,images from questions where pickable=1 and images like ?", (PAT,)).fetchall()
        print('读取', len(rows), '题')
        hits = []
        for qid, rid, qtype, stem, imgs in rows:
            try:
                fns = json.loads(imgs or '[]')
            except Exception:
                continue
            if len(fns) <= 6:
                continue
            # 只看 stem 里真的出现、且被 661 命中的图
            bad = []
            for fn in fns:
                if '【IMG:%s】' % fn not in (stem or ''):
                    continue
                w, h = app._img_px(rid, fn)
                if w >= 400 and h >= 300 and w / float(h or 1) >= 3.0:
                    bad.append((fn, w, h))
            if bad:
                hits.append((qid, rid, qtype, len(fns), bad))

        print('\n命中题数:', len(hits), '命中图数:', sum(len(h[4]) for h in hits))
        for h in hits[:15]:
            print('   #%s rid%s %s 共%d张 → 撑大的 %d 张: %s' % (
                h[0], h[1], h[2], h[3], len(h[4]),
                ' '.join('%s(%dx%d)' % (f[0].split('_')[-1], f[1], f[2]) for f in h[4][:4])))

        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题号', '卷ID', 'qtype', '图总数', '被撑到280px的图', '尺寸'])
            for qid, rid, qtype, n, bad in hits:
                w.writerow([qid, rid, qtype, n,
                            '; '.join(b[0] for b in bad),
                            '; '.join('%dx%d' % (b[1], b[2]) for b in bad)])
        print('清单 →', OUT)
