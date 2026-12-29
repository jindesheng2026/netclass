# -*- coding: utf-8 -*-
r"""scan_dupchar3.py —— 判据：同一题内 ≥2 个不同汉字各连续重复 ≥3 次

依据：730995 页脚「微信公众号：瑾言教育资料库」加字间距后，每个字被绘制 3~4 次，
形成「微×4 信×4 公×4…」的多字同时重复。单字重复（哈哈哈、学学学、口口口）
多为正常叠词或填空方框，排除。
"""
import sqlite3, re, csv, os, collections

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\逐字重复_精确_20261205.csv'
REP = re.compile(r'([\u4e00-\u9fa5])\1{2,}', re.U)

c = sqlite3.connect(DB)
cur = c.execute("select id, resource_id, seq, stem, options, pickable from questions where stem is not null")

hits = []
for qid, rid, seq, stem, opts, pk in cur:
    groups = [m.group(0) for m in REP.finditer(stem)]
    distinct = set(g[0] for g in groups)
    if len(distinct) < 2:
        continue
    # 至少一段长度 >=4（3 次的也可能是「正正正」这类）
    if max(len(g) for g in groups) < 4:
        continue
    hits.append((qid, rid, seq, ''.join(sorted(distinct))[:8], pk,
                 stem[:170].replace('\n', ' ')))

print('命中题 %d' % len(hits))
byres = collections.Counter(h[1] for h in hits)
pool_hit = sum(1 for h in hits if h[4] == 1)
print('涉及卷 %d，其中命中题本身 pickable=1 的 %d 题' % (len(byres), pool_hit))

print('\n=== top 15 卷 ===')
inpool = dict(c.execute("select resource_id,count(*) from questions where pickable=1 group by resource_id").fetchall())
for rid, n in byres.most_common(15):
    nm = c.execute("select name,grade from resources where id=?", (rid,)).fetchone()
    print('  卷%-8d 命中%3d 池内%4d  %s' % (rid, n, inpool.get(rid, 0), nm[0][:44] if nm else '?'))

print('\n=== 随机 12 条样本 ===')
import random
random.seed(7)
for h in random.sample(hits, min(12, len(hits))):
    print('  #%-8d 卷%-7d 重复字[%s] pk%d | %s' % (h[0], h[1], h[3], h[4], h[5][:110]))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '重复字', 'pickable', '题干头'])
    w.writerows(hits)
print('\n清单:', OUT)
c.close()
