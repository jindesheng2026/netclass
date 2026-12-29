# -*- coding: utf-8 -*-
"""构建 golden 回归集：300 条（200 应改 / 100 应保持）
python tools/golden_build.py
输出 data/export/golden_supfix.json
"""
import os, re, csv, json, random, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
random.seed(20261210)

# 1) before：按 qid 保留"最后一次"改动前状态
before = {}
for f in ('D9F_all_20261210_123450.json', 'D9F2_20261210_123751.json', 'D9F3_20261210_125504.json'):
    p = os.path.join(BASE, 'data', 'backup', f)
    if not os.path.exists(p):
        continue
    for b in json.load(open(p, encoding='utf-8')):
        before.setdefault(b['id'], {}).update({'stem': b.get('stem'), 'options': b.get('options'), 'analysis': b.get('analysis')})

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
path_of = dict(cur.execute('SELECT id,path FROM resources').fetchall())
now_of = {r[0]: r for r in cur.execute('SELECT id,resource_id,stem,options,analysis FROM questions')}
IDX = {'stem': 2, 'options': 3, 'analysis': 4}

items = []
# 2) 应改样例：从 before 里有变化的题随机抽
chg = []
for qid, b in before.items():
    r = now_of.get(qid)
    if not r:
        continue
    for f in ('stem', 'options', 'analysis'):
        old, new = b.get(f), r[IDX[f]]
        if old and new and old != new:
            chg.append((qid, f, old, new))
random.shuffle(chg)
for qid, f, old, new in chg[:200]:
    b = before[qid]
    items.append({'qid': qid, 'rid': now_of[qid][1], 'path': path_of.get(now_of[qid][1]), 'field': f,
                  'kind': 'change', 'before': old, 'expect': new,
                  'ev': ''.join(b.get(k) or '' for k in ('stem', 'options', 'analysis'))})

# 3) 应保持样例：剩余待定清单 + 少量 untouched 题
left = list(csv.DictReader(open(os.path.join(OUT, 'D9F_剩余待定_20261210.csv'), encoding='utf-8-sig')))
lq = []
for row in left:
    qid, f = int(row['qid']), row['字段']
    r = now_of.get(qid)
    if not r:
        continue
    lq.append((qid, f, r[IDX[f]], r[IDX[f]]))
# 去重到题级
seen = set(); pick = []
for qid, f, old, new in lq:
    if qid in seen:
        continue
    seen.add(qid); pick.append((qid, f, old, new))
for qid, f, old, new in pick[:100]:
    r = now_of[qid]
    items.append({'qid': qid, 'rid': r[1], 'path': path_of.get(r[1]), 'field': f,
                  'kind': 'keep', 'before': old, 'expect': new,
                  'ev': ''.join(x or '' for x in (r[2], r[3], r[4]))})
print('change 候选 %d，keep 候选 %d -> golden %d 条' % (len(chg), len(pick), len(items)))
gp = os.path.join(OUT, 'golden_supfix.json')
json.dump(items, open(gp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('写出', gp)
con.close()
