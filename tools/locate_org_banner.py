"""按"整行彩色条"定位机构横幅，再按资源聚合。

横幅的共同点：某几行里彩色像素几乎铺满整行宽（>=60%），且这段只占图高
的一小截；普通插图不会有"满行彩色 + 上下都是白"的结构。

输出 data/export/机构横幅_资源定位.csv：每行一个资源的横幅位置（相对坐标）
"""
import os, csv, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
SRC = r"E:\jin\netclass\data\export\图内水印条_命中.csv"
OUT = r"E:\jin\netclass\data\export\机构横幅_资源定位.csv"


def rows_with_color(path):
    try:
        im = Image.open(path); im.load()
    except Exception:
        return None
    w, h = im.size
    if w < 150 or h < 40:
        return None
    im = im.convert("RGB")
    if max(w, h) > 500:
        r = 500.0 / max(w, h)
        im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.BILINEAR)
    a = np.asarray(im, dtype=np.int16)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    col = ((np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)) > 40)
    ratio = col.mean(axis=1)          # 每行彩色占比
    H = ratio.shape[0]
    bands = []
    for zone, lo, hi in (("top", 0, max(1, int(H * 0.20))), ("bot", int(H * 0.80), H)):
        y = lo
        while y < hi:
            if ratio[y] >= 0.60:
                s = y
                while y < hi and ratio[y] >= 0.40:
                    y += 1
                e = y
                if e - s >= 2:
                    bands.append((zone, s / float(H), e / float(H), float(ratio[s:e].mean())))
            else:
                y += 1
    return bands


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    byres = collections.defaultdict(list)
    for r in rows:
        p = os.path.join(ROOT, r["rid"], r["file"])
        b = rows_with_color(p)
        if b:
            byres[r["rid"]].append((r["file"], b))
    out = []
    for rid, items in byres.items():
        sig = collections.Counter()
        store = {}
        for fn, bands in items:
            for zone, y0, y1, cov in bands:
                key = (zone, round(y0, 1), round(y1, 1))
                sig[key] += 1
                store.setdefault(key, (fn, y0, y1, cov))
        for key, n in sig.most_common(3):
            if n < 3:
                continue
            fn, y0, y1, cov = store[key]
            out.append([rid, key[0], n, len(items), round(y0, 3), round(y1, 3), round(cov, 2), fn])
    out.sort(key=lambda r: -r[2])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "区", "同位置图数", "该资源候选数", "y0", "y1", "行内彩占比", "样例"])
        w.writerows(out)
    print("资源级定位", len(out), "涉及资源", len({r[0] for r in out}))
    for r in out[:20]:
        print(r)


if __name__ == "__main__":
    main()
