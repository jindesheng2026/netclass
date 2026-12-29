# -*- coding: utf-8 -*-
"""三分类抽检：每类抽若干卷打印形态，供人工判清"""
import os, csv, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rows = list(csv.DictReader(open(os.path.join(BASE, 'data', 'export', 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig')))
by = collections.defaultdict(list)
for r in rows:
    if r['学科'] == '数学':
        by[r['分类']].append(r)


def snip(s, n=54):
    return (s or '').replace('\n', ' ')[:n]


for cls in ('学生版', '教师版(带解析)', '教师版(纯答案)', '混合'):
    print('\n===== %s（%d 卷）=====' % (cls, len(by[cls])))
    step = max(1, len(by[cls]) // 4)
    for r in by[cls][::step][:4]:
        rid = int(r['rid'])
        qs = cur.execute("SELECT seq,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq LIMIT 2", (rid,)).fetchall()
        print('rid=%-7d 题%-4s 答案率%-6s 解析率%-6s %s' % (rid, r['实际题数'], r['答案率'], r['解析率'], (r['卷名'] or '')[:40]))
        for seq, st, a, an in qs:
            print('   第%s题 %s' % (seq, snip(st)))
            print('      答案: %s | 解析: %s' % (snip(a, 18), snip(an, 26)))
con.close()
