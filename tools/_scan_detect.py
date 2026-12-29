# -*- coding: utf-8 -*-
"""筛扫描件：noanswer 数学 PDF 里，按体积降序测文本层，看有多少是「图多字少」"""
import os, sqlite3, pymupdf, collections

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT id, path, name, size, grade FROM resources
                      WHERE subject LIKE '%数学%' AND ext='.pdf' AND parse_status='noanswer'
                      ORDER BY size DESC LIMIT 120""").fetchall()
print('按体积降序取', len(rows), '卷')

cat = collections.Counter()
scan = []
for r in rows:
    p = r['path']
    if not p or not os.path.exists(p):
        cat['文件不在'] += 1
        continue
    try:
        doc = pymupdf.open(p)
        n = len(doc)
        chars = sum(len(doc[j].get_text()) for j in range(min(3, n)))
        per = chars / min(3, n)
        doc.close()
    except Exception:
        cat['打不开'] += 1
        continue
    cpx = per
    if cpx < 30:
        cat['扫描件(每页<30字)'] += 1
        scan.append((r['id'], r['size'] // 1024, n, round(cpx), r['grade'], (r['name'] or '')[:44]))
    elif cpx < 200:
        cat['字很少'] += 1
    else:
        cat['有文本层'] += 1
print(cat)
print('\n扫描件样例（卷id, KB, 页数, 每页字数, 年级, 卷名）:')
for x in scan[:20]:
    print(' ', x)
