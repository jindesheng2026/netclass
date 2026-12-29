# -*- coding: utf-8 -*-
"""全量图片体检（六条判据）。python tools\img_audit_full.py"""
import sqlite3, json, os, csv, collections, time
from PIL import Image, ImageStat
Image.MAX_IMAGE_PIXELS = None
import numpy as np

DB = r"E:\jin\netclass\data\app.db"; MEDIA = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\图片体检_全量_20261205.csv"
PROG = r"E:\jin\netclass\data\export\_imgprog.txt"

c = sqlite3.connect(DB)
rows0 = c.execute("""select q.resource_id, q.images from questions q join resources r on q.resource_id=r.id
  where q.pickable=1 and r.subject in ('数学','物理','化学')
    and q.images is not null and q.images<>'' and q.images<>'[]'""").fetchall()
files = []
for rid, s in rows0:
    try: names = json.loads(s)
    except: continue
    for n in names: files.append((rid, n))
files = list(dict.fromkeys(files))
total = len(files)
print("总图 %d" % total, flush=True)

hits = collections.Counter(); t0 = time.time(); done = 0
f = open(OUT, "w", newline="", encoding="utf-8-sig")
wr = csv.writer(f); wr.writerow(["题图", "卷id", "问题", "详情", "宽", "高", "字节", "路径"])

def emit(rid, name, p, kind, detail, w=0, h=0, sz=0):
    hits[kind] += 1
    wr.writerow([name, rid, kind, detail, w, h, sz, p])

for rid, name in files:
    done += 1
    p = os.path.join(MEDIA, str(rid), name)
    try:
        if not os.path.exists(p): emit(rid, name, p, "文件缺失", ""); continue
        sz = os.path.getsize(p)
        if sz == 0: emit(rid, name, p, "0字节", ""); continue
        try:
            im = Image.open(p)
            if im.mode in ("RGBA", "LA", "P", "PA"):
                cv = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(cv, mask=cv.split()[-1]); im = bg
            else: im = im.convert("RGB")
            w, h = im.size
        except Exception as e:
            emit(rid, name, p, "无法打开", str(e)[:60]); continue
        # 大图降采样，防内存爆
        scale = 1
        if w * h > 2e7: scale = 4
        elif w * h > 6e6: scale = 2
        if scale > 1: im2 = im.resize((max(1, w//scale), max(1, h//scale)))
        else: im2 = im
        g = im2.convert("L"); st = ImageStat.Stat(g); mean, sd = st.mean[0], st.stddev[0]
        if mean > 252 and sd < 3: emit(rid, name, p, "全白", "mean=%.0f sd=%.1f" % (mean, sd), w, h, sz); continue
        if mean < 6: emit(rid, name, p, "全黑", "mean=%.0f" % mean, w, h, sz); continue
        if sz < 1500 and max(w, h) > 300: emit(rid, name, p, "极低信息", "%dx%d %dB" % (w, h, sz), w, h, sz); continue
        nw = min(im2.size[0], 600); nh = max(20, int(nw * im2.size[1] / max(1, im2.size[0])))
        a = np.asarray(g.resize((nw, nh)), dtype=np.float32)
        if a.shape[0] >= 40 and a.shape[1] >= 80:
            lap = np.abs(np.diff(a, axis=0)[:, :-1] + np.diff(a, axis=1)[:-1, :])
            if lap.var() < 12: emit(rid, name, p, "模糊", "lapVar=%.1f %dx%d" % (lap.var(), w, h), w, h, sz)
    except Exception as e:
        try: emit(rid, name, p, "处理异常", str(e)[:60])
        except: pass
    finally:
        if done % 20000 == 0:
            el = time.time() - t0
            f.flush()
            msg = "进度 %d/%d (%.1f%%) %.0fs 剩约 %.0f 分 | 命中 %s" % (done, total, 100.0*done/total, el, (total-done)/max(1, done/el)/60, dict(hits))
            open(PROG, "w", encoding="utf-8").write(msg + "\n"); print(msg, flush=True)
f.close()
el = time.time() - t0
msg = "完成 %d 张 %.0f 分钟 | 命中 %d (%.2f%%) | %s" % (total, el/60, sum(hits.values()), 100.0*sum(hits.values())/total, dict(hits))
open(PROG, "w", encoding="utf-8").write(msg + "\n"); print(msg, flush=True)
