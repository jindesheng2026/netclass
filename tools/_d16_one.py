# -*- coding: utf-8 -*-
import os, sys, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import parser, db, textkit
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 739391
r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
st, qs, msg, qu = parser.parse_resource(r)
print('status=%s msg=%s 题=%d' % (st, msg, len(qs)))
for q in qs[:3]:
    print('  #%s type=%s ans=[%s] ana=[%s]' % (q['seq'], q['qtype'], (q.get('answer') or '')[:20],
          (q.get('analysis') or '')[:40]))
    print('     STEM全文 len=%d: %s' % (len(q['stem'] or ''), (q['stem'] or '')[:300]))
lines, imgs = textkit.extract_text_lines(r['path'])
print('--- 原文 L398-414 ---')
for i in range(398, min(415, len(lines))):
    print('%4d %s' % (i, lines[i][:90]))
