# -*- coding: utf-8 -*-
"""跨卷验证：新公式图判据在各卷的命中率 + 代表性卷渲染截图"""
import os, re, sys, json, sqlite3, random
os.environ.setdefault('NETCLASS_TEST', '1')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import app as A

DB = os.path.join(BASE, 'data', 'app.db')
con = sqlite3.connect(DB)
cur = con.cursor()

IMG_RE = A.IMG_RE
rows = cur.execute("""
 SELECT id, resource_id, stem FROM questions
 WHERE stem LIKE '%【IMG:%'
   AND (length(stem) - length(replace(stem,'【IMG:','')))/6 >= 6
 LIMIT 400
""").fetchall()

hit_q = 0
hit_img = 0
tot_img = 0
vol_hit = set()
for qid, rid, stem in rows:
    fns = IMG_RE.findall(stem)
    if not fns:
        continue
    n = 0
    for fn in fns:
        name = A._media_name(fn)
        tot_img += 1
        if A._wmf_is_formula(rid, name):
            n += 1
            hit_img += 1
    if n:
        hit_q += 1
        vol_hit.add(rid)
print('抽样题(图>=6):', len(rows), ' 命中公式图的题:', hit_q,
      '(%.1f%%)' % (100.0 * hit_q / len(rows)),
      ' 图命中:', hit_img, '/', tot_img, ' 涉及卷:', len(vol_hit))

# 渲染耗时 & 输出尺寸
import time
t0 = time.time()
probes = []
for rid in (733897, 734072, 16978, 31777, 734048):
    r = cur.execute("""SELECT id, stem FROM questions WHERE resource_id=? AND stem LIKE '%【IMG:%'
        ORDER BY (length(stem) - length(replace(stem,'【IMG:','')))/6 DESC LIMIT 1""", (rid,)).fetchone()
    if r:
        probes.append((rid, r[0], r[1]))
with A.app.test_request_context():
    for rid, qid, stem in probes:
        t = time.time()
        html = str(A.render_q(stem, rid))
        el = (time.time() - t)
        print('rid', rid, 'qid', qid, 'imgs', len(IMG_RE.findall(stem)), 'render %.3fs' % el, 'len', len(html))
    # 再跑一遍（缓存后）
    t = time.time()
    for rid, qid, stem in probes:
        A.render_q(stem, rid)
    print('二次(缓存后) %.3fs' % (time.time() - t))
print('总 %.2fs' % (time.time() - t0))
con.close()
