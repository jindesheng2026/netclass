# -*- coding: utf-8 -*-
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import parser, db, textkit
r = dict(db.q1('SELECT * FROM resources WHERE id=?', (739465,)))
lines, imgs = textkit.extract_text_lines(r['path'])
KEY = '上海黄浦'


def show(tag, ls):
    idx = next((i for i, x in enumerate(ls) if KEY in x), None)
    print('== %s 行%d ==' % (tag, len(ls)))
    if idx is None:
        print('  KEY 消失')
        return
    for j in range(idx, min(idx + 5, len(ls))):
        print('  %4d %s' % (j, ls[j][:70]))


show('原文', lines)
cur = parser.clean_lines(lines); show('clean', cur)
cur = parser._mark_special_labels(cur); show('lbl', cur)
cur = parser._comma_numbering(cur); show('comma', cur)
cur = parser._score_numbering(cur); show('score', cur)
cur = parser._di_numbering(cur); show('di', cur)
cur = parser._noisy_prefix(cur); show('noisy', cur)
cur = parser._example_variant_numbering(cur); show('example', cur)
cur = parser._prefixed_numbering(cur, '数学'); show('prefixed', cur)
cur = parser._meta_prefix_numbering(cur, '数学'); show('meta', cur)
cur = parser._paren_blank_numbering(cur, '数学'); show('paren', cur)
cur = parser._choice_auto_number(cur); show('choiceauto', cur)
