# -*- coding: utf-8 -*-
"""验证例/变式切题后的答案率与题干质量。用法：python tools/_ev_probe2.py --show 737251"""
import argparse
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import parser
import textkit
from tools._ev_probe import rewrite


def main(show):
    rows = db.qall("SELECT id,name,path,ext,subject FROM resources WHERE parse_status='failed' ORDER BY id")
    n = 0
    tot = ans = 0
    for r in rows:
        if r['ext'] != '.docx':
            continue
        try:
            lines = textkit.extract_text_lines(r['path'])[0]
        except Exception:
            continue
        nl, hit = rewrite(lines)
        if hit < 3:
            continue
        qs = parser.parse_lines(nl, subject=r['subject'] or '')
        if len(qs) < 5:
            continue
        a = sum(1 for q in qs if (q.get('answer') or '').strip())
        n += 1
        tot += len(qs)
        ans += a
        print('%6d %-44s %2d题 有答案%2d  %s' % (r['id'], (r['name'] or '')[:42], len(qs), a,
                                                '无答案卷' if a == 0 else ''))
        if show and str(r['id']) == str(show):
            for q in qs[:4]:
                print('  --- seq=%s %s ans=%r score=%s' % (q['seq'], q['qtype'],
                                                           (q.get('answer') or '')[:40], q.get('score')))
                print('     题面:', re.sub(r'【IMG:[^】]*】', '[图]', q['stem'])[:220].replace('\n', ' '))
                print('     选项:', [re.sub(r'【IMG:[^】]*】', '[图]', o)[:40] for o in (q.get('options') or [])])
    print('\n%d 卷 共 %d 题，其中有答案 %d 题（%.1f%%）' % (n, tot, ans, 100.0 * ans / max(tot, 1)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--show', default='')
    main(ap.parse_args().show)
