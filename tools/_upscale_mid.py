# -*- coding: utf-8 -*-
"""把 120-299px 宽、图形成像（够高、不是长条公式）的配图放大到 >=320px 宽。
- 只动参考答案清单里筛出来的文件
- 原图备份到 data\export\中图原图_20261206\{rid}\
- 多线程
"""
import csv, os, sys, time, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
MEDIA = r"E:\jin\netclass\data\media"
BK = r"E:\jin\netclass\data\export\中图原图_20261206"
LIST = r"E:\jin\netclass\data\export\中图_120_299_20261206.csv"

items = []
with open(LIST, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        w, h = int(r["w"]), int(r["h"])
        if h < 60 or h / float(w) < 0.35:
            continue          # 长条/扁片是公式碎图，放大反而破坏行内比例
        items.append((r["rel"], w, h))
print("待放大", len(items), flush=True)

def work(it):
    rel, w, h = it
    rid, fn = rel.split("/", 1)
    fp = os.path.join(MEDIA, rid, fn)
    if not os.path.exists(fp):
        return ("miss", rel)
    try:
        with Image.open(fp) as im:
            im.load()
            if im.size[0] >= 300:
                return ("skip", rel)
            tw = max(320, min(640, int(round(im.size[0] * 2))))
            th = int(round(im.size[1] * tw / float(im.size[0])))
            # 备份
            bd = os.path.join(BK, rid)
            os.makedirs(bd, exist_ok=True)
            bp = os.path.join(bd, fn)
            if not os.path.exists(bp):
                shutil.copy2(fp, bp)
            mode = im.mode
            im2 = im.convert("RGBA" if mode in ("RGBA", "LA", "P") else "RGB")
            im2 = im2.resize((tw, th), Image.LANCZOS)
            im2 = im2.filter(ImageFilter.UnsharpMask(radius=1.2, percent=110, threshold=3))
            im2.save(fp, "PNG", optimize=True)
        return ("ok", rel)
    except Exception as e:
        return ("err", "%s %s" % (rel, e))

t0 = time.time(); done = ok = err = 0
with ThreadPoolExecutor(max_workers=4) as ex:
    for st, rel in ex.map(work, items):
        done += 1
        if st == "ok": ok += 1
        elif st == "err":
            err += 1
            print("ERR", rel, flush=True)
        if done % 1000 == 0:
            print("进度 %d/%d ok %d err %d 用时 %.0fs" % (done, len(items), ok, err, time.time() - t0), flush=True)
print("完成 处理 %d ok %d err %d 用时 %.0fs" % (done, ok, err, time.time() - t0), flush=True)
