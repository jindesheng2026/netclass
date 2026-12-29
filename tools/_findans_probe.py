# -*- coding: utf-8 -*-
"""探：无答案题能不能找到同源答案卷、答案卷文本长什么样"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import review_kit, parser

c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
c.row_factory = sqlite3.Row
rows = c.execute("SELECT q.id,q.resource_id,q.seq,q.stem,r.name FROM questions q "
                 "JOIN resources r ON r.id=q.resource_id "
                 "WHERE (q.answer IS NULL OR TRIM(q.answer)='') AND q.pickable=1 "
                 "ORDER BY q.id LIMIT 12").fetchall()
try:
    import pymupdf
except Exception:
    import fitz as pymupdf

for q in rows:
    sibs = review_kit.sibling_answersheets(q['resource_id'], q['name'], limit=3)
    print('#%s rid=%s seq=%s | %s' % (q['id'], q['resource_id'], q['seq'], (q['stem'] or '')[:38]))
    print('   答案卷候选:', [(s['id'], s['name'][:34], s['answer_count']) for s in sibs])
    if sibs:
        pdf = review_kit.to_pdf(sibs[0]['id'])
        if pdf:
            doc = pymupdf.open(pdf)
            t = '\n'.join(doc[p].get_text() for p in range(min(2, doc.page_count)))
            doc.close()
            print('   前 200 字:', re.sub(r'\s+', ' ', t)[:200])
