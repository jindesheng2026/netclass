# -*- coding: utf-8 -*-
"""看 noanswer 的讲义卷有没有可配对的解析版/教师版（只查不写）。"""
import csv
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import answer_fill
import db

rids = [int(r['rid']) for r in csv.DictReader(
    open(os.path.join(ROOT, 'data', 'export', '_failed_ev.csv'), encoding='utf-8-sig'))
    if r['新状态'] == 'noanswer']
print('noanswer %d 卷，查配对：' % len(rids))
hit = 0
for rid in rids:
    r = db.q1("SELECT name FROM resources WHERE id=?", (rid,))
    try:
        src = answer_fill.find_pair(rid)
    except Exception as e:
        print('  %6d 配对异常 %s' % (rid, e))
        continue
    if src:
        hit += 1
        print('  %6d 有配对 -> %s' % (rid, (src.get('name') or '')[:50]))
    else:
        print('  %6d 无配对  %s' % (rid, (r['name'] or '')[:44]))
print('\n可配对 %d / %d' % (hit, len(rids)))
