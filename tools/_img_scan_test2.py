# -*- coding: utf-8 -*-
import sqlite3, json, random, os, csv, collections, time
from PIL import Image, ImageStat, ImageDraw
Image.MAX_IMAGE_PIXELS = None
import numpy as np
DB = r"E:\jin\netclass\data\app.db"; MEDIA = r"E:\jin\netclass\data\media"
c = sqlite3.connect(DB); rng = random.Random(20261205)
rids = [r[0] for r in c.execute("""select distinct q.resource_id from questions q join resources r on q.resource_id=r.id
  where q.pickable=1 and r.subject in ('数学','物理','化学') and q.images is not null and q.images not in ('','[]')""")]
sample = rng.sample(rids, 30)
files = []
for rid in sample:
    for (s,) in c.execute("select images from questions where resource_id=? and pickable=1 and images is not null and images<>'' and images<>'[]'", (rid,)):
        try: names = json.loads(s)
        except: continue
        for n in names: files.append((rid, n))
files = list(dict.fromkeys(files))
hits = collections.Counter(); rows = []; t0 = time.time()
def add(rid, name, p, kind, detail):
    hits[kind] += 1; rows.append({"题图": name, "卷id": rid, "问题": kind, "详情": detail, "路径": p})
for rid, name in files:
    p = os.path.join(MEDIA, str(rid), name)
    if not os.path.exists(p): add(rid, name, p, "文件缺失", ""); continue
    sz = os.path.getsize(p)
    if sz == 0: add(rid, name, p, "0字节", ""); continue
    try:
        im = Image.open(p)
        if im.mode in ("RGBA","LA","P","PA"):
            im2 = Image.new("RGB", im.size, "white"); im2.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1]); im = im2
        else: im = im.convert("RGB")
        w, h = im.size
    except Exception as e:
        add(rid, name, p, "无法打开", str(e)[:60]); continue
    st = ImageStat.Stat(im.convert("L")); mean, sd = st.mean[0], st.stddev[0]
    ar = max(w,h)/max(1, min(w,h))
    if mean > 252 and sd < 3: add(rid, name, p, "全白", "mean=%.0f sd=%.1f" % (mean, sd))
    elif mean < 6: add(rid, name, p, "全黑", "mean=%.0f" % mean)
    elif w*h > 5e7: add(rid, name, p, "超大像素", "%dx%d=%.1f亿" % (w, h, w*h/1e8))
    elif max(w,h) > 6000 and ar <= 15: add(rid, name, p, "超长边(非切条)", "%dx%d ar=%.1f" % (w, h, ar))
    elif ar > 20 and min(w,h) < 60: add(rid, name, p, "极端细条", "%dx%d ar=%.0f" % (w, h, ar))
    elif w < 40 or h < 12: add(rid, name, p, "过小", "%dx%d" % (w, h))
    elif sz < 1500 and max(w,h) > 300: add(rid, name, p, "极低信息", "%dx%d %dB" % (w, h, sz))
    else:
        nw = min(w, 600); nh = max(20, int(nw*h/w))
        g = np.asarray(im.convert("L").resize((nw, nh)), dtype=np.float32)
        if g.shape[0] >= 40 and g.shape[1] >= 80:
            lap = np.abs(np.diff(g, axis=0)[:, :-1] + np.diff(g, axis=1)[:-1, :])
            if lap.var() < 12: add(rid, name, p, "模糊", "lapVar=%.1f %dx%d" % (lap.var(), w, h))
print("图片 %d | 耗时 %.1fs | 命中 %s" % (len(files), time.time()-t0, dict(hits)))
out = r"E:\jin\netclass\data\export\图片体检_小样30卷_20261205.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w0 = csv.DictWriter(f, fieldnames=["题图","卷id","问题","详情","路径"]); w0.writeheader(); w0.writerows(rows)
print("CSV", out, len(rows))
# 拼图
if rows:
    cols, cw, ch = 3, 420, 200
    rs = [r for r in rows if os.path.exists(r["路径"])][:9]
    n = max(1, len(rs)); rw = (n+cols-1)//cols
    canvas = Image.new("RGB", (cols*cw, rw*(ch+22)), "white"); dr = ImageDraw.Draw(canvas)
    for i, r in enumerate(rs):
        im = Image.open(r["路径"]).convert("RGB")
        im.thumbnail((cw-10, ch-10))
        x, y = (i%cols)*cw, (i//cols)*(ch+22)
        canvas.paste(im, (x+5, y+20)); dr.text((x+5, y+4), ("%s %s" % (r["问题"], r["详情"]))[:52], fill="black")
    canvas.save(r"E:\jin\netclass\data\export\_imgtest_grid.png")
    print("拼图 ->", r"E:\jin\netclass\data\export\_imgtest_grid.png", len(rs))
for r in rows[:12]: print(" %-14s %-22s %s" % (r["问题"], r["题图"], r["详情"]))
