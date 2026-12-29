# -*- coding: utf-8 -*-
"""扫「学生版 + 解析版 同文件」的卷（解析必然按段错位的高危形态）"""
import os, sqlite3, pymupdf, csv, time, collections

ROOT = r'E:\jin\netclass'
con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT id, path, name, ext, question_count FROM resources
                      WHERE ext='.pdf' AND (name LIKE '%分层练习%' OR name LIKE '%一课一练%'
                         OR name LIKE '%同步练习%' OR name LIKE '%课时练%')""").fetchall()
print('候选卷', len(rows))

STU = ('学生版', '（学生版）')
ANS = ('解析版', '（解析版）', '答案版', '教师版')
hit = []
t0 = time.time()
for i, r in enumerate(rows):
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    try:
        doc = pymupdf.open(p)
        n = len(doc)
        head = ''.join(doc[j].get_text() for j in range(min(3, n)))
        tail = ''.join(doc[j].get_text() for j in range(max(0, n - 4), n))
        has_stu = ('学生版' in head) or ('学生版' in tail)
        has_ans = any(k in head for k in ANS) or any(k in tail for k in ANS)
        # 解析版通常在后半段
        mid = doc[n // 2].get_text() if n > 3 else ''
        if has_stu and (has_ans or any(k in mid for k in ANS)):
            hit.append((r['id'], r['name'], n, r['question_count']))
        doc.close()
    except Exception as e:
        pass
    if i % 500 == 0:
        print('%d/%d 命中 %d %.0fs' % (i, len(rows), len(hit), time.time() - t0))

print('\n命中', len(hit), '用时 %.0fs' % (time.time() - t0))
OUT = os.path.join(ROOT, 'data', 'export', '学生版解析版同文件_%s.csv' % time.strftime('%Y%m%d_%H%M%S'))
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', '卷名', '页数', '题量'])
    for x in hit:
        w.writerow(list(x))
print('清单', OUT)
print(collections.Counter(x[3] // 10 * 10 for x in hit).most_common(8))
