# -*- coding: utf-8 -*-
"""全库扫描：题干带「如图」但配图分辨率过小的题"""
import sqlite3, json, os, struct, collections, random
MEDIA = r"E:\jin\netclass\data\media"
def png_size(fp):
    try:
        with open(fp, 'rb') as f:
            head = f.read(24)
        if head[:8] != b'\x89PNG\r\n\x1a\n': return None
        return struct.unpack('>II', head[16:24])
    except Exception:
        return None
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.resource_id rid, q.stem, q.images from questions q
  where q.pickable=1 and coalesce(q.images,'') not in ('','[]')""").fetchall()
print("池内带图题", len(rows), flush=True)
small = []; tiny = 0; nofile = 0; notpng = 0
for r in rows:
    if '如图' not in (r['stem'] or ''): continue
    try: imgs = json.loads(r['images'])
    except Exception: continue
    best = (0, 0)
    for x in imgs:
        fn = x if isinstance(x, str) else (x.get('path') or x.get('f') or '')
        fp = os.path.join(MEDIA, str(r['rid']), os.path.basename(fn))
        if not os.path.exists(fp):
            nofile += 1; continue
        wh = png_size(fp)
        if not wh:
            notpng += 1; continue
        if wh[0] * wh[1] > best[0] * best[1]: best = wh
    if best[0] and best[0] < 300 and best[1] >= 60:
        small.append((r['id'], r['rid'], best[0], best[1]))
print("「如图」且最大图宽<300、高>=60 的题：", len(small), "｜ 缺文件", nofile, "｜ 非PNG", notpng, flush=True)
c = collections.Counter()
for _, _, w, h in small:
    if w < 120: c['<120'] += 1
    elif w < 180: c['120-179'] += 1
    elif w < 240: c['180-239'] += 1
    else: c['240-299'] += 1
print("宽度分档：", dict(c))
random.seed(11)
print("\n抽样 12：")
for x in random.sample(small, min(12, len(small))):
    print("  #%s rid=%s %dx%d" % x)
import csv
p = r"E:\jin\netclass\data\export\小图_如图题_20261206.csv"
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w = csv.writer(f); w.writerow(['题号','卷id','图宽','图高']); w.writerows(small)
print("清单 ->", p)
con.close()
