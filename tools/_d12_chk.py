# -*- coding: utf-8 -*-
"""抽检：可回填答案是否正确、同版本对里题数差最大的卷"""
import sqlite3, csv, os, collections, hashlib, re
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export'
c = sqlite3.connect(DB).cursor()

print('=== 一、可回填抽检 6 例')
rows = list(csv.DictReader(open(os.path.join(OUT, 'D12_可回填答案_20261210.csv'), encoding='utf-8-sig')))
sel = rows[::max(len(rows) // 6, 1)][:6]
for r in sel:
    qid = int(r['qid'])
    a = c.execute('select stem,answer from questions where id=?', (qid,)).fetchone()
    d = c.execute('select stem,answer,analysis from questions where resource_id=? and stem like ?',
                  (int(r['rid_donor']), a[0][:12] + '%')).fetchone()
    print('\n missing rid=%s donor rid=%s' % (r['rid_missing'], r['rid_donor']))
    print('  A(缺) 题干: %s' % (a[0] or '')[:70])
    print('  A(缺) 答案: [%s]' % (a[1] or ''))
    if d:
        print('  B(供) 题干: %s' % (d[0] or '')[:70])
        print('  B(供) 答案: [%s]  解析: %s' % ((d[1] or ''), (d[2] or '')[:50]))
    same = d and re.sub(r'\s', '', d[0] or '') == re.sub(r'\s', '', a[0] or '')
    print('  → 题干完全一致: %s' % bool(same))

print('\n=== 二、同版本对里题数差最大（同一原卷两套解析互相打脸）')
pairs = list(csv.DictReader(open(os.path.join(OUT, 'D12_同源卷对_20261210.csv'), encoding='utf-8-sig')))
cls = {int(r['rid']): r['分类'] for r in csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig'))}
cands = [p for p in pairs if cls.get(int(p['rid_a'])) == cls.get(int(p['rid_b']))]
cands.sort(key=lambda p: -abs(int(p['nq_a']) - int(p['nq_b'])))
for p in cands[:8]:
    print('  %-7s %-7s %2s/%2s jac=%.2f  %s | %s' % (p['rid_a'], p['rid_b'], p['nq_a'], p['nq_b'],
          float(p['jaccard']), (p['name_a'] or '')[:26], (p['name_b'] or '')[:26]))
diffs = collections.Counter()
for p in cands:
    d = abs(int(p['nq_a']) - int(p['nq_b']))
    diffs['差0' if d == 0 else ('差1-2' if d <= 2 else ('差3-5' if d <= 5 else '差>5'))] += 1
print(' 题数差分布', dict(diffs), ' 同版本对 %d' % len(cands))
