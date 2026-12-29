# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
try:
    import fitz
except Exception as e:
    print('pymupdf 不可用:', e); sys.exit(0)
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
for qid in (1143081, 12873, 1127371):
    q = c.execute("SELECT id,resource_id,seq,stem,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        print('#%d 不在库' % qid); continue
    v = c.execute("SELECT id,path,name,ext FROM resources WHERE id=?", (q['resource_id'],)).fetchone()
    p = os.path.join(v['path'], v['name']) if v['path'] else ''
    print('\n#%d rid=%d ext=%s 存在=%s\n  %s' % (qid, v['id'], v['ext'], os.path.exists(p), p[:90]))
    if v['ext'] != '.pdf' or not os.path.exists(p):
        continue
    doc = fitz.open(p)
    key = re.sub(r'【IMG:[^】]*】|\s', '', q['stem'] or '')[:12]
    hit = None
    for i, page in enumerate(doc):
        if page.search_for(key):
            hit = i; break
    print('  共 %d 页，题干前12字「%s」定位到页 %s' % (len(doc), key, hit))
    doc.close()
c.close()
