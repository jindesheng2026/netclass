# -*- coding: utf-8 -*-
"""全库扫描 A 类：真插图被插在句中、render_q 走 836 → 压成 max-height:1.2em（≈19px）
判据（严）：
  1) 图在文本中间（前后都有字符）
  2) _img_px: 0<w<=400, 0<h<=400, 0.55<=h/w<=1.8
  3) _img_ink: segs<=1 且 r>=0.12
  4) 尺寸够大：max(w,h)>=180 且 min(w,h)>=100（单字母图多在 40pt 以内）
  5) 紧邻 4 字内不含「、」「，」列举分隔（排除 a、b、c 列举型字母图）
"""
import sys, os, re, json, csv, time
sys.path.insert(0, r'E:\jin\netclass')
import db, app

LIMIT = None
for a in sys.argv[1:]:
    if a.startswith('--limit='):
        LIMIT = int(a.split('=')[1])

IMG_RE = app.IMG_RE
OUT = r'E:\jin\netclass\data\export\图太小_行内字高_候选_20261214.csv'

rows = []
n_q = 0
n_mark = 0
t0 = time.time()

def near_sep(s, pos0, pos1):
    left = s[max(0, pos0 - 4):pos0]
    right = s[pos1:pos1 + 4]
    return ('、' in left) or ('、' in right) or ('，' in left) or ('，' in right)

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        sql = ("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis "
               "from questions q where q.pickable=1 "
               "and (q.stem like '%【IMG:%' or q.options like '%【IMG:%' or q.analysis like '%【IMG:%')")
        cur = c.execute(sql)
        while True:
            batch = cur.fetchmany(2000)
            if not batch:
                break
            for r in batch:
                qid, rid, seq, qtype, stem, options, answer, analysis = r
                n_q += 1
                hits = []
                for label, txt in (('题干', stem), ('选项', options), ('解析', analysis)):
                    if not txt or '【IMG:' not in txt:
                        continue
                    for m in IMG_RE.finditer(txt):
                        fn = m.group(1)
                        before = txt[:m.start()].rstrip()
                        after = txt[m.end():].lstrip()
                        if not before or not after:
                            continue
                        n_mark += 1
                        w, h = app._img_px(rid, fn)
                        if not (0 < w <= 400 and 0 < h <= 400):
                            continue
                        if not (0.55 <= h / float(w) <= 1.8):
                            continue
                        if max(w, h) < 180 or min(w, h) < 100:
                            continue
                        if near_sep(txt, m.start(), m.end()):
                            continue
                        segs, ratio = app._img_ink(rid, fn)
                        if segs <= 1 and ratio >= 0.12:
                            ctx = (txt[max(0, m.start() - 18):m.start()].replace('\n', ' ')
                                   + '⟦图⟧' + txt[m.end():m.end() + 18].replace('\n', ' '))
                            hits.append((label, fn, w, h, ctx))
                if hits:
                    rows.append([qid, rid, seq, qtype, answer or '', len(hits),
                                 '; '.join('%s:%s(%dx%d)' % (f, fn, w, h) for f, fn, w, h, ctx in hits),
                                 hits[0][4],
                                 (stem or '')[:70].replace('\n', ' ')])
                if LIMIT and n_q >= LIMIT:
                    break
            if LIMIT and n_q >= LIMIT:
                break

print('扫描题数 %d，命中夹字图 %d，候选题 %d，耗时 %.1fs' % (n_q, n_mark, len(rows), time.time() - t0))
if rows:
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['题号', '卷ID', '题序', '题型', '答案', '命中图数', '命中图', '首个上下文', '题干前70字'])
        wr.writerows(rows)
    print('已写', OUT)
