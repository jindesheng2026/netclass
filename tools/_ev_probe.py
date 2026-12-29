# -*- coding: utf-8 -*-
"""试验：把「【例N】/【变式N-M】」锚点的专题讲义改写成标准题号，看能切出多少题。
只读，不写库。用法：python tools/_ev_probe.py --n 20
"""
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

EV = re.compile(r'^\s*【\s*(例|例题|变式|真题)\s*(\d{1,3})(?:\s*[-－]\s*(\d{1,3}))?\s*】\s*(.*)$')
GRP = re.compile(r'^\s*【\s*(题型|知识点|考点|方法|技巧|重难点|易错点|专题)\s*[^】]{0,40}】')


def rewrite(lines):
    out, k, explain = [], 0, True
    hit = 0
    for l in lines:
        if GRP.match(l):
            explain = True
            continue
        m = EV.match(l)
        if m:
            hit += 1
            explain = False
            k += 1
            out.append('%d．%s' % (k, m.group(4).strip()))
            continue
        if explain:
            continue
        out.append(l)
    return out, hit


def main(n):
    rows = db.qall("SELECT id,name,path,ext,subject FROM resources WHERE parse_status='failed' ORDER BY id")
    tot_old = tot_new = 0
    good = 0
    for r in rows:
        if r['ext'] != '.docx':
            continue
        if n and good >= n:
            break
        if not os.path.exists(r['path']):
            print('  缺文件', r['id'])
            continue
        try:
            lines = textkit.extract_text_lines(r['path'])[0]
        except Exception as e:
            print('  读取失败', r['id'], e)
            continue
        old = parser.parse_lines(lines, subject=r['subject'] or '')
        nl, hit = rewrite(lines)
        if hit < 3:
            continue
        new = parser.parse_lines(nl, subject=r['subject'] or '')
        tot_old += len(old)
        tot_new += len(new)
        good += 1
        flag = 'OK ' if len(new) >= 5 else '少 '
        print('%s %6d  %-42s 原%2d -> 新%2d  (例/变式 %d)' % (
            flag, r['id'], (r['name'] or '')[:40], len(old), len(new), hit))
    print('\n合计 %d 卷：原 %d 题 -> 新 %d 题' % (good, tot_old, tot_new))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=20)
    main(ap.parse_args().n)
