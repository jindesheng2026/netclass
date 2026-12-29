# -*- coding: utf-8 -*-
u"""全库扫描：题干混入答案/解析/解答 的题（在池）"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
DB = r'data\app.db'
MARKS = [u'【答案】', u'【解析】', u'【解答】', u'【分析】', u'【详解】', u'【点评】',
         u'答案：', u'解析：', u'解答：', u'分析：', u'答：']
c = sqlite3.connect(DB, timeout=300)
cond = ' OR '.join("q.stem LIKE '%%%s%%'" % m for m in MARKS)
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.stem,q.has_answer,r.subject,r.grade,r.name
    FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE q.pickable=1 AND (%s)""" % cond).fetchall()
print(u'在池命中 %d 题' % len(rows))
subj = collections.Counter(); grade = collections.Counter(); rid = set(); mark = collections.Counter()
pos = collections.Counter(); hasans = collections.Counter()
for i, r, seq, stem, ha, s, g, name in rows:
    rid.add(r); subj[s or u'—'] += 1; grade[g or u'—'] += 1
    posi = {}
    for m in MARKS:
        k = stem.find(m)
        if k >= 0:
            mark[m] += 1
            posi[m] = k
    first = min(posi.values()) if posi else -1
    L = len(stem)
    if first < 0:
        pos['x'] += 1
    elif first <= 20:
        pos['head'] += 1
    elif first >= L - 120:
        pos['tail'] += 1
    else:
        pos['mid'] += 1
    hasans[str(ha)] += 1
print(u'涉及卷 %d' % len(rid))
print(u'按科目:'); [print(u'  %s %d' % kv) for kv in subj.most_common(8)]
print(u'按年级:'); [print(u'  %s %d' % kv) for kv in grade.most_common(8)]
print(u'标记分布:'); [print(u'  %s %d' % kv) for kv in mark.most_common()]
print(u'标记位置:', dict(pos))
print(u'已有答案:', dict(hasans))
with open(r'data\export\MIX_题干混答案清单_20261212.csv', 'w', encoding='utf-8-sig', newline='') as f:
    import csv
    w = csv.writer(f)
    w.writerow(['id', 'resource_id', 'seq', 'subject', 'grade', 'has_answer', 'stem_head', '卷名'])
    for i, r, seq, stem, ha, s, g, name in rows:
        w.writerow([i, r, seq, s or '', g or '', ha, (stem or '')[:80].replace('\n', ' '), (name or '')[:60]])
print(u'清单已写 data\\export\\MIX_题干混答案清单_20261212.csv')
