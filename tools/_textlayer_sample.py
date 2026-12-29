# -*- coding: utf-8 -*-
"""随机抽样测文本层：数学 PDF 里到底有多少「扫描件」（每页字符 <30）"""
import os, sqlite3, pymupdf, collections, random

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

def sample(status, n):
    return con.execute("""SELECT id,path,name,grade,size FROM resources
                          WHERE subject LIKE '%数学%' AND ext='.pdf' AND parse_status=?
                          ORDER BY RANDOM() LIMIT ?""", (status, n)).fetchall()

cat = collections.Counter()
low = []
for status, n in (('noanswer', 200), ('parsed', 100)):
    rows = sample(status, n)
    for r in rows:
        p = r['path']
        if not p or not os.path.exists(p):
            cat[(status, '文件不在')] += 1
            continue
        try:
            doc = pymupdf.open(p)
            pages = len(doc)
            chars = sum(len(doc[j].get_text()) for j in range(min(4, pages)))
            per = chars / max(1, min(4, pages))
            doc.close()
        except Exception:
            cat[(status, '打不开')] += 1
            continue
        if per < 30:
            cat[(status, '扫描件')] += 1
            low.append((r['id'], status, pages, round(per), r['grade'], (r['name'] or '')[:40]))
        elif per < 200:
            cat[(status, '字很少')] += 1
            low.append((r['id'], status, pages, round(per), r['grade'], (r['name'] or '')[:40]))
        else:
            cat[(status, '正常文本层')] += 1
print(cat)
print('\n每页字符 <200 的卷:')
for x in low[:25]:
    print(' ', x)
