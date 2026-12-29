# -*- coding: utf-8 -*-
"""图太多太小（#1284611）：先摸分布 —— 每题图数、图尺寸、题干汉字数"""
import os, sys, json, re, random, sqlite3
from PIL import Image
BASE = r"E:\jin\netclass"
MEDIA = os.path.join(BASE, 'data', 'media')
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
HAN = re.compile(u'[\u4e00-\u9fff]')

rows = conn.execute(
    "select id,resource_id,stem,images from questions where pickable=1 and images is not null and images!='[]'"
).fetchall()
print('在池有图题', len(rows))

def imgs_of(js):
    try:
        v = json.loads(js or '[]')
        return v if isinstance(v, list) else []
    except Exception:
        return []

buckets = {}
stat = []
for qid, rid, stem, js in rows:
    n = len(imgs_of(js))
    b = '>=10' if n >= 10 else ('5-9' if n >= 5 else ('2-4' if n >= 2 else '1'))
    buckets[b] = buckets.get(b, 0) + 1
    if n >= 10:
        stat.append((qid, rid, n, len(HAN.findall(stem or '')), stem or '', js))
print('图数分布', buckets)

# 抽样量尺寸
random.seed(9)
samp = random.sample(stat, min(300, len(stat)))
w_lt120 = h_lt30 = 0
tot = 0
per_q = []
for qid, rid, n, han, stem, js in samp:
    ws, hs = [], []
    for f in imgs_of(js):
        p = os.path.join(MEDIA, str(rid), os.path.basename(f))
        if not os.path.exists(p):
            p2 = os.path.join(MEDIA, f)
            p = p2 if os.path.exists(p2) else p
        if os.path.exists(p):
            try:
                im = Image.open(p)
                ws.append(im.width); hs.append(im.height)
            except Exception:
                pass
    if not ws:
        continue
    per_q.append((qid, rid, n, han, sum(ws) / len(ws), max(ws), min(ws), sum(1 for x in ws if x < 120), len(ws)))
    w_lt120 += sum(1 for x in ws if x < 120)
    h_lt30 += sum(1 for x in hs if x < 30)
    tot += len(ws)
print('抽样题', len(per_q), '图', tot, '宽<120 占 %.1f%%' % (100.0 * w_lt120 / max(tot, 1)), '高<30 占 %.1f%%' % (100.0 * h_lt30 / max(tot, 1)))
print('\n--- 抽 18 题样例（qid 卷 图数 汉字 平均宽 最大宽 最小宽 窄图数） ---')
for r in random.sample(per_q, min(18, len(per_q))):
    print('#%d 卷%d 图%d 汉字%d 均宽%.0f 最大%d 最小%d 窄<120:%d/%d' % r)
