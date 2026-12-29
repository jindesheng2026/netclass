# -*- coding: utf-8 -*-
"""全库数学 PDF 扫描件普查（不限 parse_status），分 scan / weak 两档"""
import os, json, sqlite3, pymupdf, time, collections

ROOT = r'E:\jin\netclass'
con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT id,path,name,grade,edition,size,parse_status,question_count,answer_count
                      FROM resources WHERE subject LIKE '%数学%' AND ext='.pdf' ORDER BY id""").fetchall()
print('待测', len(rows))

scan, weak = [], []
t0 = time.time()
for i, r in enumerate(rows):
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    try:
        doc = pymupdf.open(p)
        n = len(doc)
        k = min(3, n)
        chars = sum(len(doc[j].get_text()) for j in range(k))
        imgs = sum(len(doc[j].get_images(full=True)) for j in range(k))
        doc.close()
    except Exception:
        continue
    per = chars / max(1, k)
    base = dict(id=r['id'], name=r['name'], grade=r['grade'], pages=n, per=round(per),
                imgs=imgs, kb=r['size'] // 1024, st=r['parse_status'],
                q=r['question_count'], a=r['answer_count'], path=p)
    if per < 30 and imgs >= k:
        scan.append(base)
    elif 30 <= per < 200:
        weak.append(base)
    if (i + 1) % 500 == 0:
        print('  %d/%d scan %d weak %d %.0fs' % (i + 1, len(rows), len(scan), len(weak), time.time() - t0), flush=True)

os.makedirs(os.path.join(ROOT, 'data', 'export'), exist_ok=True)
with open(os.path.join(ROOT, 'data', 'export', '数学扫描件_全库.json'), 'w', encoding='utf-8') as f:
    json.dump(dict(scan=scan, weak=weak), f, ensure_ascii=False, indent=1)
print('scan', len(scan), 'weak', len(weak))
print('scan 按状态', collections.Counter(x['st'] for x in scan).most_common())
print('scan 年级', collections.Counter(x['grade'] for x in scan).most_common())
print('scan 里含"答案"卷名的', sum(1 for x in scan if '答案' in (x['name'] or '')))
