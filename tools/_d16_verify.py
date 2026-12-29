# -*- coding: utf-8 -*-
"""带 media 抽取（与 parse_resource 一致）对比不带 media，定位答案行为何丢失"""
import os, sys, tempfile
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import parser, db, textkit
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 739465
r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
md = os.path.join(ROOT, 'data', 'img', 'p%d' % rid)
os.makedirs(md, exist_ok=True)
for tag, media in (('无media', None), ('带media', md)):
    lines, imgs = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    n_ans = sum(1 for x in lines if '【答案】' in x)
    lines2 = parser._example_variant_numbering(lines)
    qs = parser.parse_lines(lines2, r.get('unit') or '', r.get('subject') or '', keep_num=True)
    print('%s: 行%d 【答案】行%d 图%d → 题%d 答案%d' % (tag, len(lines), n_ans, len(imgs or []),
          len(qs), sum(1 for q in qs if q.get('answer'))))
    idx = next((i for i, x in enumerate(lines) if '上海黄浦' in x), 0)
    for j in range(idx, min(idx + 4, len(lines))):
        print('    %4d %s' % (j, lines[j][:80]))
