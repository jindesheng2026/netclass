# -*- coding: utf-8 -*-
"""D249 回归：textkit 改造后，PDF 卷解析结果是否仍正常（只解析不写库）"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import time
import db
import parser as P

rows = db.qall("""SELECT id, name, path FROM resources
                  WHERE ext='.pdf' AND question_count>=8 ORDER BY RANDOM() LIMIT 8""")
for r in rows:
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    t = time.time()
    try:
        status, qs, msg, quality = P.parse_resource(r)
        print('rid %-8s %-10s 题%3d  %.1fs  %s' % (r['id'], status, len(qs),
                                                 time.time() - t, (msg or '')[:90]))
        sp = sum(1 for q in qs if '【IMG:' in (q.get('stem') or ''))
        nc = sum(1 for q in qs if (q.get('_cov') or 1) >= 0.6)
        print('          题干带图 %d，原卷对照覆盖率≥0.6 %d' % (sp, nc))
    except Exception as e:
        print('rid %-8s ERR %s: %s' % (r['id'], type(e).__name__, e))
