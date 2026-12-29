# -*- coding: utf-8 -*-
u"""退回样本诊断：题号是否在页上、题干是否在文本层、图在哪"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
import review_kit as rk

CJK = re.compile(u'[\u4e00-\u9fff]'); IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
for qid in [int(x) for x in sys.argv[1:]] or [1150, 411, 188]:
    q = c.execute('SELECT id,resource_id,seq,src_seq,stem,qtype FROM questions WHERE id=?', (qid,)).fetchone()
    if not q:
        print('q%s 不存在' % qid); continue
    q = dict(q)
    box = rk.locate_box(q)
    pdf = rk.to_pdf(q['resource_id'])
    print('=' * 60)
    print('q=%s rid=%s src_seq=%s 题干=%r' % (qid, q['resource_id'], q['src_seq'], re.sub(u'\n', u'|', q['stem'] or '')[:60]))
    print('  locate_box ->', box)
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    doc = pymupdf.open(pdf)
    seq = rk._seq_of(q)
    pat = re.compile(u'^\\s*%d\\s*[．.、]' % seq)
    for i in range(doc.page_count):
        txt = doc[i].get_text()
        if pat.search(txt.strip()):
            print('  第%d页 文本层里出现「%d．」' % (i + 1, seq))
            break
    else:
        print('  全卷文本层都没找到「%d．」题号' % seq)
    head = re.sub(u'\\s', '', IMG.sub(u'', q['stem'] or u''))[:12]
    found = any(head and head in re.sub(u'\\s', '', doc[i].get_text()) for i in range(doc.page_count))
    print('  题干前 12 字「%s」在文本层: %s' % (head, found))
    print('  页面数 %d' % doc.page_count)
    doc.close()
