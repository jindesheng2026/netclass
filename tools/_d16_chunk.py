# -*- coding: utf-8 -*-
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import parser, db, textkit
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 739465
r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))

_orig = parser._build_question
seen = [0]


def wrap(num, chunk, *a, **kw):
    q = _orig(num, chunk, *a, **kw)
    if seen[0] < 4:
        seen[0] += 1
        txt = '\n'.join(chunk)
        print('--- num=%s chunk%d行 含【答案】=%s | _extract_fields=%s | q.answer=%s' % (
            num, len(chunk), '【答案】' in txt, parser._extract_fields(txt)[0][:20],
            (q or {}).get('answer')))
        print('    chunk前80: %s' % txt[:80].replace('\n', ' / '))
    return q


parser._build_question = wrap
lines, imgs = textkit.extract_text_lines(r['path'])
qs = parser.parse_lines(lines, '七上', '数学')
print('题=%d 答案=%d' % (len(qs), sum(1 for q in qs if q.get('answer'))))
