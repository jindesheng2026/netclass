# -*- coding: utf-8 -*-
"""#13577 公式图修复：全库规模 + 误伤风险扫描
1) 图数>=6 的题量、卷量
2) 有同名 .wmf 且 wmf 含文字的卷（会被本轮新逻辑命中）
3) 抽样 200 卷：wmf 同时含文字 + 大量线条/多边形（真几何图风险）
"""
import os, re, sys, json, sqlite3, struct, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')
MEDIA = config.MEDIA_DIR

def wmf_info(p):
    """返回 (有文字, 线条记录数)"""
    try:
        b = open(p, 'rb').read(40000)
    except Exception:
        return (False, 0)
    off = 22 if b[:4] == b'\xd7\xcd\xc6\x9a' else 0
    off += 18
    txt = 0
    line = 0
    while off + 6 <= len(b):
        try:
            size, func = struct.unpack_from('<IH', b, off)
        except Exception:
            break
        if size < 3:
            break
        if func == 0x0A32:
            txt += 1
        elif func in (0x0324, 0x0325, 0x0418, 0x0213, 0x041B, 0x061C):
            line += 1
        off += size * 2
        if func == 0:
            break
    return (txt > 0, line)

con = sqlite3.connect(DB)
cur = con.cursor()

# 1) 图数分布
print('=== 1. 题干图数 ===')
q = """SELECT id, resource_id,
       (length(stem) - length(replace(stem, '【IMG:', ''))) / 6 AS nimg
       FROM questions WHERE stem LIKE '%【IMG:%'
         AND (length(stem) - length(replace(stem, '【IMG:', ''))) / 6 >= 6"""
cur.execute(q)
rows = cur.fetchall()
print('图数>=6 的题:', len(rows), '涉及卷:', len(set(r[1] for r in rows)))
cur.execute(q.replace('>= 6', '>= 20'))
r2 = cur.fetchall()
print('图数>=20 的题:', len(r2), '涉及卷:', len(set(r[1] for r in r2)))

# 2) media 目录：有 png + 同名 wmf 的卷
print('\n=== 2. media 里 png 带同名 wmf ===')
vols = []
for rid in os.listdir(MEDIA):
    if not rid.isdigit():
        continue
    d = os.path.join(MEDIA, rid)
    try:
        fs = os.listdir(d)
    except Exception:
        continue
    wmfs = set(f[:-4] for f in fs if f.lower().endswith('.wmf'))
    if not wmfs:
        continue
    pngs = [f for f in fs if f.lower().endswith('.png') and f[:-4] in wmfs]
    if pngs:
        vols.append((int(rid), len(pngs), len(wmfs)))
vols.sort(key=lambda x: -x[1])
print('含「png 有同名 wmf」的卷:', len(vols), '图片总数:', sum(v[1] for v in vols))
print('TOP15 卷:', vols[:15])

# 3) 抽样判误伤：wmf 既有文字又有大量线条
print('\n=== 3. 抽样 60 卷判误伤（文字+线条并存=疑似几何图）===')
random.seed(7)
sample = random.sample(vols, min(60, len(vols)))
tot = both = 0
examples = []
for rid, npng, _n in sample:
    d = os.path.join(MEDIA, str(rid))
    fs = [f for f in os.listdir(d) if f.lower().endswith('.wmf')]
    for f in fs[:30]:
        has_txt, line = wmf_info(os.path.join(d, f))
        if has_txt:
            tot += 1
            if line >= 8:
                both += 1
                if len(examples) < 10:
                    examples.append((rid, f, line))
print('带文字 wmf 抽样数:', tot, ' 其中线条>=8（疑似几何图）:', both,
      ('%.1f%%' % (100.0 * both / tot) if tot else ''))
print('样例:', examples)
con.close()
