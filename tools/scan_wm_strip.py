"""被引用图上的"固定水印条/机构标识"检测。

三种已知形态（都是模板化的，颜色和位置很固定，不需要 OCR）：
  yellow  黄色横条：学科网「来自学科网(ZXXK.COM)」这类黄底条
  blue    底部蓝条：教辅的「逐字研读题干…第 N 页」标语条
  teal    顶部青色大字：机构名 + 二维码（如"跃哥数学"）

输出 data/export/图内水印条_命中.csv
"""
import os, sys, csv, re, sqlite3, multiprocessing as mp
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

DB = r"E:\jin\netclass\data\app.db"
ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\图内水印条_命中.csv"


def analyze(path):
    try:
        im = Image.open(path); im.load()
    except Exception:
        return None
    w, h = im.size
    if w < 200 or h < 40:
        return None
    im = im.convert("RGB")
    if max(w, h) > 420:
        r = 420.0 / max(w, h)
        im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.BILINEAR)
    a = np.asarray(im, dtype=np.int16)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    H, W = R.shape
    hits = []

    yellow = (R > 190) & (G > 165) & (B < 135) & ((R - B) > 70)
    if yellow.sum() > 200:
        ys, xs = np.where(yellow)
        bh = (ys.max() - ys.min() + 1) / float(H)
        bw = (xs.max() - xs.min() + 1) / float(W)
        if bw > 0.45 and bh < 0.30 and yellow.mean() > 0.010:
            hits.append("yellow")

    blue = (B > 135) & ((B - R) > 55) & ((B - G) > 30)
    if blue.sum() > 200:
        band = blue[int(H * 0.80):, :]
        if band.mean() > 0.020:
            hits.append("blue")
        top = blue[:int(H * 0.16), :]
        if top.mean() > 0.030:
            hits.append("teal")

    if not hits:
        return None
    return [w, h, "+".join(sorted(set(hits)))]


def refs():
    c = sqlite3.connect(DB)
    seen, out = set(), []
    for rid, stem in c.execute("SELECT resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%'"):
        for name in re.findall(r"【IMG:([^】]+)】", stem or ""):
            base = re.sub(r"\.(wmf|emf)$", ".png", name, flags=re.I)
            k = (rid, base)
            if k not in seen:
                seen.add(k); out.append(k)
    return out


def work(item):
    rid, fn = item
    p = os.path.join(ROOT, str(rid), fn)
    if not os.path.exists(p):
        return None
    r = analyze(p)
    if not r:
        return None
    return [rid, fn, r[0], r[1], r[2]]


def main():
    items = refs()
    print("被引用图", len(items), flush=True)
    hits = []
    with mp.Pool(max(4, (os.cpu_count() or 8) - 1)) as pool:
        for i, r in enumerate(pool.imap_unordered(work, items, chunksize=200), 1):
            if r:
                hits.append(r)
            if i % 100000 == 0:
                print("已查 %d 命中 %d" % (i, len(hits)), flush=True)
    print("检查 %d 命中 %d" % (len(items), len(hits)))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "w", "h", "类型"])
        w.writerows(hits)
    print("已写", OUT)


if __name__ == "__main__":
    main()
