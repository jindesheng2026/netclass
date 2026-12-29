# -*- coding: utf-8 -*-
"""看一卷 PDF 第 N 页的行序（判定「选项在前、题干在后」的文本层错序）"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, config, map_paper as mp
import fitz
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 19098
npages = int(sys.argv[2]) if len(sys.argv) > 2 else 1
r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
p = r['path']
if not os.path.isabs(p):
    p = os.path.join(config.MEDIA_DIR, p)
print('卷', rid, r['name'])
print('路径', p, os.path.exists(p))
doc = fitz.open(p)
for pg in range(min(npages, doc.page_count)):
    page = doc[pg]
    lines = mp.page_lines(page)
    print('=== 第%d页 %d 行' % (pg + 1, len(lines)))
    for i, t in enumerate(lines[:60]):
        y = t[0]
        txt = t[2]
        print('%3d| y=%4d %s' % (i, int(y), txt))
doc.close()
