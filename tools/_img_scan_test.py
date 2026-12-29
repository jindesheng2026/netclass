# -*- coding: utf-8 -*-
import sqlite3, json, random, os, csv, collections, time
from PIL import Image, ImageStat
Image.MAX_IMAGE_PIXELS = None
import numpy as np

DB = r"E:\jin\netclass\data\app.db"; MEDIA = r"E:\jin\netclass\data\media"
c = sqlite3.connect(DB)
rng = random.Random(20261205)
rids = [r[0] for r in c.execute("""select distinct q.resource_id from questions q join resources r on q.resource_id=r.id
  where q.pickable=1 and r.subject in ('数学','物理','化学') and q.images is not null and q.images not in ('','[]')""")]
sample = rng.sample(rids, 30)
print("抽样卷", len(sample))
files = []
for rid in sample:
    for (s,) in c.execute("select images from questions where resource_id=? and pickable=1 and images is not null and images<>'' and images<>'[]'", (rid,)):
        try: names = json.loads(s)
        except: continue
        for n in names: files.append((rid, n))
files = list(dict.fromkeys(files))
print("图片数", len(files))

hits = collections.Counter(); rows = []
t0 = time.time()
for rid, name in files:
    p = os.path.join(MEDIA, str(rid), name)
    base = dict(rid=rid, file=name, path=p)
    if not os.path.exists(p): hits["文件缺失"] += 1; rows.append({**base, "问题": "文件缺失", "详情": ""}); continue
    sz = os.path.getsize(p)
    if sz == 0: hits["0字节"] += 1; rows.append({**base, "问题": "0字节", "详情": ""}); continue
    try:
        im = Image.open(p)
        if im.mode in ("RGBA","LA","P","PA"):
            im2 = Image.new("RGB", im.size, "white"); im2.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1]); im = im2
        else: im = im.convert("RGB")
        w, h = im.size
    except Exception as e:
        hits["无法打开"] += 1; rows.append({**base, "问题": "无法打开", "详情": str(e)[:60]}); continue
    d = ""
    st = ImageStat.Stat(im.convert("L"))
    mean, sd = st.mean[0], st.stddev[0]
    if mean > 252 and sd < 3: hits["全白"] += 1; d = "mean=%.0f sd=%.1f" % (mean, sd)
    elif mean < 6: hits["全黑"] += 1; d = "mean=%.0f" % mean
    elif w*h > 5e7: hits["超大像素"] += 1; d = "%dx%d=%.1f亿" % (w, h, w*h/1e8)
    elif max(w,h) > 6000: hits["超长边"] += 1; d = "%dx%d" % (w, h)
    elif max(w,h)/max(1,min(w,h)) > 20: hits["极端宽高比"] += 1; d = "%dx%d ratio=%.1f" % (w, h, max(w,h)/max(1,min(w,h)))
    elif w < 40 or h < 12: hits["过小"] += 1; d = "%dx%d" % (w, h)
    elif sz < 1500 and max(w,h) > 300: hits["疑似纯色/极低信息"] += 1; d = "%dx%d %dB" % (w, h, sz)
    else:
        g = np.asarray(im.convert("L").resize((min(w,600), max(20,int(min(w,600)*h/w)))), dtype=np.float32)
        if g.shape[0] >= 40 and g.shape[1] >= 80:
            lap = np.abs(np.diff(g, axis=0)[:, :-1] + np.diff(g, axis=1)[:-1, :])
            if lap.var() < 12: hits["模糊"] += 1; d = "lapVar=%.1f %dx%d" % (lap.var(), w, h)
    if d: rows.append({**base, "问题": list(hits)[-1] if False else "", "详情": d})
print("耗时 %.1fs" % (time.time()-t0))
print("命中", dict(hits) if hits else "无")
print("有详情行", len(rows))
for k in range(min(8, len(rows))): print("  ", rows[k]["rid"], rows[k]["file"], rows[k]["详情"])
