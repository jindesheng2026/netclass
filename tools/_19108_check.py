# -*- coding: utf-8 -*-
u"""看 19108 / 19109 两卷库里与重解的对照"""
import os, sys, sqlite3, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import parser, review_kit
try:
    import pymupdf
except Exception:
    import fitz as pymupdf
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=90)
c.row_factory = sqlite3.Row
for rid in (19108, 19109):
    rr = dict(c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone())
    qs = c.execute('SELECT id,seq,pickable,stem,options FROM questions WHERE resource_id=? ORDER BY seq,id', (rid,)).fetchall()
    print(u'=== 卷 %s | %s | 库里 %d 题' % (rid, (rr.get('name') or '')[:40], len(qs)))
    for q in qs:
        print(u'  #%s seq=%s p=%s | %s | %s' % (q['id'], q['seq'], q['pickable'],
              (q['stem'] or '').replace('\n', ' ')[:50], (q['options'] or '')[:46]))
    pdf = review_kit.to_pdf(rid)
    if not pdf:
        print(u'  没有 PDF'); continue
    doc = pymupdf.open(pdf)
    lines = []
    for p in range(doc.page_count):
        lines.extend(doc[p].get_text().split('\n'))
    doc.close()
    got = parser.parse_lines(lines, keep_num=True, subject=rr.get('subject') or '')
    print(u'  重解 %d 题：' % len(got))
    for i, g in enumerate(got):
        print(u'   %2d num=%-4s | %s | %s' % (i, g.get('num'), (g.get('stem') or '').replace('\n', ' ')[:50],
                                             json.dumps(g.get('options') or [], ensure_ascii=False)[:60]))
