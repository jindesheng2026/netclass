# -*- coding: utf-8 -*-
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import parser, db, textkit
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 739465
r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
lines, imgs = textkit.extract_text_lines(r['path'])


def cnt(ls, k='【答案】'):
    return sum(1 for x in ls if k in x)


print('原文 %d 行，含【答案】 %d 行' % (len(lines), cnt(lines)))
steps = [
    ('clean_lines', lambda ls: parser.clean_lines(ls)),
    ('_mark_special_labels', lambda ls: parser._mark_special_labels(ls)),
    ('_comma_numbering', lambda ls: parser._comma_numbering(ls)),
    ('_example_variant', lambda ls: parser._example_variant_numbering(ls)),
    ('_prefixed', lambda ls: parser._prefixed_numbering(ls, '数学')),
    ('_meta_prefix', lambda ls: parser._meta_prefix_numbering(ls, '数学')),
    ('_paren_blank', lambda ls: parser._paren_blank_numbering(ls, '数学')),
    ('_choice_auto', lambda ls: parser._choice_auto_number(ls)),
]
cur = lines
for name, fn in steps:
    try:
        cur = fn(cur)
        print('%-20s 行%d 含答案%d' % (name, len(cur), cnt(cur)))
    except Exception as e:
        print('%-20s 失败 %s' % (name, e))
