# -*- coding: utf-8 -*-
"""诊断：化学 docx 只切出 0 题的原因"""
import os, sys, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db, textkit, parser
db.connect()
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 0
r = db.q1('select * from resources where id=?', (rid,))
print(r['name'])
lines, imgs = textkit.extract_text_lines(r['path'], None, 'x', subsup=True)
txt = [x if isinstance(x, str) else str(x) for x in lines]
print('行数', len(txt), '图', len(imgs or []))
for i, ln in enumerate(txt[:45]):
    print('%03d| %s' % (i, ln[:110]))
print('... 中部 ...')
for i, ln in enumerate(txt[len(txt)//2: len(txt)//2 + 15], len(txt)//2):
    print('%03d| %s' % (i, ln[:110]))
print('NUM_LINE 命中行数:', sum(1 for ln in txt if parser.NUM_LINE.match(ln)))
print('detect_answer_start:', parser.detect_answer_start(txt))
qs = parser.parse_lines(txt, '', '化学')
print('题', len(qs), '答', sum(1 for q in qs if q.get('has_answer')))
