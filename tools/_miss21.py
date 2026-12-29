# -*- coding: utf-8 -*-
import sqlite3, pymupdf

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
rows = [r for r in con.execute('SELECT id,seq,stem,answer,analysis FROM questions WHERE resource_id=53644 ORDER BY seq')
        if not (r['answer'] or '').strip()]
print('缺答案 %d 条' % len(rows))
for r in rows:
    print('seq%-4d id%-8d %s' % (r['seq'], r['id'], (r['stem'] or '').replace('\n', ' / ')[:90]))
    print('        解析:', (r['analysis'] or '')[:60].replace('\n', ' / '))

p = con.execute('SELECT path FROM resources WHERE id=53644').fetchone()['path']
doc = pymupdf.open(p)
print('\nPDF 页数', len(doc))
for i in range(min(3, len(doc))):
    t = doc[i].get_text()
    print('--- p%d %d 字' % (i, len(t)))
doc.close()
