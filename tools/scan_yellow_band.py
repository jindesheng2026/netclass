"""专找"整张图就是一条黄色水印"的情况（学科网 ZXXK 黄条）。

之前按"图内横幅"扫会漏掉这类——因为黄条铺满整张图，高度占比 100%。
判据收紧到颜色与形状：黄像素 >35%、高 <=90、宽高比 >=3、宽 >=250。
"""
import os, sys, csv, re, sqlite3, multiprocessing as mp
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

DB = r"E:\jin\netclass\data\app.db"
ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\黄条水印_命中.csv"


def check(p):
    try:
        with Image.open(p) as im:
            im.load()
            w, h = im.size
            if not (250 <= w <= 1600 and 16 <= h <= 90 and w / float(h) >= 3.0):
                return None
            a = np.asarray(im.convert("RGB").resize((min(w, 400), max(1, int(h * min(w, 400) / w)))), dtype=np.int16)
    except Exception:
        return None
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    yellow = (R > 190) & (G > 165) & (B < 140) & ((R - B) > 60)
    yr = float(yellow.mean())
    if yr < 0.35:
        return None
    mx = np.maximum(np.maximum(R, G), B)
    mn = np.minimum(np.minimum(R, G), B)
    black = float(((mx < 110) & ((mx - mn) < 40)).mean())
    if black > 0.25:
        return None      # 黑字多的多半是黄色高亮的正文，不是水印条
    return [w, h, round(yr, 2)]


def refs():
    c = sqlite3.connect(DB)
    seen, out = set(), []
    for rid, stem in c.execute("SELECT resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%'"):
        for n in re.findall(r"【IMG:([^】]+)】", stem or ""):
            b = re.sub(r"\.(wmf|emf)$", ".png", n, flags=re.I)
            if (rid, b) not in seen:
                seen.add((rid, b)); out.append((rid, b))
    return out


def work(item):
    rid, fn = item
    p = os.path.join(ROOT, str(rid), fn)
    if not os.path.exists(p):
        return None
    r = check(p)
    return [rid, fn, r[0], r[1], r[2]] if r else None


def main():
    items = refs()
    print("被引用图", len(items), flush=True)
    hits = []
    with mp.Pool(max(4, (os.cpu_count() or 8) - 1)) as pool:
        for i, r in enumerate(pool.imap_unordered(work, items, chunksize=400), 1):
            if r:
                hits.append(r)
            if i % 200000 == 0:
                print("已查", i, "命中", len(hits), flush=True)
    print("命中", len(hits))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "w", "h", "黄占比"])
        w.writerows(hits)


if __name__ == "__main__":
    main()
