# -*- coding: utf-8 -*-
import sqlite3, json, random, os, csv, collections, time
from PIL import Image, ImageStat
Image.MAX_IMAGE_PIXELS = None
import numpy as np
DB = r"E:\jin\netclass\data\app.db"; MEDIA = r"E:\jin\netclass\data\media"
c = sqlite3.connect(DB)
rids = [r[0] for r in c.execute("""select distinct q.resource_id from questions q join resources r on q.resource_id=r.id
  where q.pickable=1 and r.subject in ('数学','物理','化学') and q.images is not null and q.images not in ('','[]')""")]
sample = random.Random(20261205).sample(rids, 200)
files = []
for rid in sample:
    for (s,) in c.execute("select images from questions where resource_id=? and pickable=1 and images is not null and images<>'' and images<>'[]'", (rid,)):
        try: names = json.loads(s)
        except: continue
        for n in names: files.append((rid, n))
files = list(dict.fromkeys(files))
hits = collections.Counter(); rows = []; t0 = time.time()
def add(rid, name, p, kind, detail, w=0, h=0, sz=0):
    hits[kind] += 1; rows.append({"题图": name, "卷id": rid, "问题": kind, "详情": detail, "宽": w, "高": h, "字节": sz, "路径": p})
for rid, name in files:
    p = os.path.join(MEDIA, str(rid), name)
    if not os.path.exists(p): add(rid, name, p, "文件缺失", ""); continue
    sz = os.path.getsize(p)
    if sz == 0: add(rid, name, p, "0字节", ""); continue
    try:
        im = Image.open(p)
        if im.mode in ("RGBA","LA","P","PA"):
            cv = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(cv, mask=cv.split()[-1]); im = bg
        else: im = im.convert("RGB")
        w, h = im.size
    except Exception as e:
        add(rid, name, p, "无法打开", str(e)[:60]); continue
    g = im.convert("L"); st = ImageStat.Stat(g); mean, sd = st.mean[0], st.stddev[0]
    ar = max(w,h)/max(1, min(w,h)); mn = min(w,h); mx = max(w,h)
    if mean > 252 and sd < 3: add(rid, name, p, "全白", "mean=%.0f sd=%.1f" % (mean, sd), w, h, sz)
    elif mean < 6: add(rid, name, p, "全黑", "mean=%.0f" % mean, w, h, sz)
    elif w*h > 5e7: add(rid, name, p, "超大像素", "%dx%d" % (w,h), w, h, sz)
    elif w < 15 or h < 15: add(rid, name, p, "极小", "%dx%d" % (w,h), w, h, sz)
    elif sz < 1500 and mx > 300: add(rid, name, p, "极低信息", "%dx%d %dB" % (w,h,sz), w, h, sz)
    elif mn < 40 and ar > 1.6 and mx < 150: add(rid, name, p, "细碎条", "%dx%d ar=%.1f" % (w,h,ar), w, h, sz)
    else:
        nw = min(w, 600); nh = max(20, int(nw*h/w))
        a = np.asarray(g.resize((nw, nh)), dtype=np.float32)
        if a.shape[0] >= 40 and a.shape[1] >= 80:
            lap = np.abs(np.diff(a, axis=0)[:, :-1] + np.diff(a, axis=1)[:-1, :])
            if lap.var() < 12: add(rid, name, p, "模糊", "lapVar=%.1f %dx%d" % (lap.var(),w,h), w, h, sz)
dt = time.time()-t0
print("图 %d | %.1fs (%.0f 张/秒) | 命中 %d (%.2f%%)" % (len(files), dt, len(files)/max(1,dt), len(rows), 100.0*len(rows)/len(files)))
for k,v in hits.most_common(): print("   %-8s %d" % (k,v))
out = r"E:\jin\netclass\data\export\图片体检_200卷_校准_20261205.csv"
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w0 = csv.DictWriter(f, fieldnames=["题图","卷id","问题","详情","宽","高","字节","路径"]); w0.writeheader(); w0.writerows(rows)
print("CSV", out, len(rows))
# 细碎条 拼图
import collections as C
items = [r for r in rows if r["问题"]=="细碎条"][:12]
from PIL import ImageDraw
cols, cw2, ch2 = 4, 300, 160
rw = max(1,(len(items)+cols-1)//cols)
cvv = Image.new("RGB",(cols*cw2, rw*(ch2+26)),(248,248,248)); dr = ImageDraw.Draw(cvv)
for i,r in enumerate(items):
    im = Image.open(r["路径"]).convert("RGB"); im.thumbnail((cw2-14, ch2-14))
    x,y = (i%cols)*cw2, (i//cols)*(ch2+26)
    dr.rectangle([x+2,y+2,x+cw2-2,y+ch2+22], outline=(205,205,205))
    dr.text((x+7,y+6), ("%s %s %sx%s" % (r["卷id"], r["问题"], r["宽"], r["高"]))[:42], fill="black")
    cvv.paste(im, (x+7,y+24))
cvv.save(r"E:\jin\netclass\data\export\_img200_frag.png"); print("拼图", len(items))
