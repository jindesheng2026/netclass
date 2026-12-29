# -*- coding: utf-8 -*-
"""试：把某一页文本喂给 parse_lines，看能否解析出题、能否认领到指定题。"""
import sqlite3, sys, os, io, difflib, re, json
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(r'E:\jin\netclass')
import parser, review_kit

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row

def page_text(rid, pages):
    import pymupdf
    pdf = review_kit.to_pdf(rid)
    doc = pymupdf.open(pdf)
    try:
        return [doc[p - 1].get_text() for p in pages if p <= doc.page_count]
    finally:
        doc.close()

def try_q(qid):
    q = dict(c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone())
    rid = q['resource_id']
    loc = review_kit.locate(q)
    pages = loc.get('pages') or []
    print('#%s rid=%s pages=%s exact=%s' % (qid, rid, pages, loc.get('exact')))
    txt = '\n'.join(page_text(rid, pages))
    lines = [x for x in txt.split('\n')]
    got = parser.parse_lines(lines, unit_hint='', subject='', keep_num=True)
    print('  解析出 %d 题' % len(got))
    for g in got[:8]:
        print('   num=%s | %s' % (g.get('num'), (g.get('stem') or '')[:50]))
    # 认领
    base = (q.get('stem') or '')[:60]
    best = None
    for g in got:
        s = difflib.SequenceMatcher(None, base, (g.get('stem') or '')[:60]).ratio()
        o = difflib.SequenceMatcher(None, q.get('options') or '', json.dumps(g.get('options'), ensure_ascii=False)).ratio()
        sc = s + 1.2 * o
        if not best or sc > best[0]:
            best = (sc, g)
    if best:
        print('  最佳 score=%.2f num=%s stem=%s' % (best[0], best[1].get('num'), (best[1].get('stem') or '')[:70]))
        print('   opts=%s ans=%s' % (best[1].get('options'), best[1].get('answer')))

for qid in (2089538, 2089547):
    try_q(qid)
