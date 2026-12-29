# -*- coding: utf-8 -*-
"""验证：PDF 卷能否用题干关键词定位到页（抽样 20 题）"""
import sqlite3, os, re
import pymupdf

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

rows = c.execute("""SELECT q.id, q.resource_id, q.stem, r.path, r.ext
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE r.ext='.pdf' AND q.pickable=1 AND LENGTH(q.stem)>30
                    GROUP BY q.resource_id LIMIT 20""").fetchall()

ok = miss = nofile = 0
for q in rows:
    p = q['path']
    if not os.path.exists(p):
        nofile += 1
        print('#%-8d 文件不存在 %s' % (q['id'], p[:60]))
        continue
    key = re.sub(r'【IMG:[^】]*】|\s|[，。、：；]', '', q['stem'] or '')[:10]
    doc = pymupdf.open(p)
    page = None
    for i in range(len(doc)):
        if doc[i].search_for(key):
            page = i
            break
    doc.close()
    if page is None:
        miss += 1
        print('#%-8d 未定位「%s」(%d页)' % (q['id'], key, 0))
    else:
        ok += 1
        print('#%-8d 页%d 「%s」' % (q['id'], page + 1, key))
print('\n定位成功 %d / 未定位 %d / 文件缺 %d' % (ok, miss, nofile))
c.close()
