# -*- coding: utf-8 -*-
"""全量筛：noanswer 数学 PDF 中真正的扫描件（每页文字 <30），输出候选清单 JSON"""
import os, json, sqlite3, pymupdf, time

ROOT = r'E:\jin\netclass'
con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT id,path,name,grade,edition,size FROM resources
                      WHERE subject LIKE '%数学%' AND ext='.pdf' AND parse_status='noanswer'
                      ORDER BY id""").fetchall()
print('待测', len(rows))

out = []
t0 = time.time()
for i, r in enumerate(rows):
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    try:
        doc = pymupdf.open(p)
        n = len(doc)
        k = min(2, n)
        chars = sum(len(doc[j].get_text()) for j in range(k))
        imgs = sum(len(doc[j].get_images(full=True)) for j in range(k))
        doc.close()
    except Exception:
        continue
    per = chars / max(1, k)
    if per < 30 and imgs >= k:   # 无文字且有图 = 扫描件
        out.append(dict(id=r['id'], name=r['name'], grade=r['grade'], edition=r['edition'],
                        pages=n, chars=chars, imgs=imgs, kb=r['size'] // 1024, path=p))
    if (i + 1) % 500 == 0:
        print('  %d/%d  命中 %d  %.0fs' % (i + 1, len(rows), len(out), time.time() - t0), flush=True)

out.sort(key=lambda x: -x['pages'])
fn = os.path.join(ROOT, 'data', 'export', '扫描件_数学_无答案_候选.json')
os.makedirs(os.path.dirname(fn), exist_ok=True)
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('命中扫描件', len(out), '→', fn)
from collections import Counter
print(Counter(x['grade'] for x in out).most_common())
