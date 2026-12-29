"""在已聚好的(资源,角)簇内验证：这些图在同一位置画的到底是不是同一个图案。

插图即使在同一个角落，每张也不一样；机构 logo 是重复盖章的，裁剪后
dHash 距离会很小。按 12% 距离阈值算簇内一致率，>=80% 才判机构标。
"""
import os, csv, json, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
SRC = r"E:\jin\netclass\data\export\角标logo_资源聚类.csv"
OUT = r"E:\jin\netclass\data\export\角标logo_确认.csv"


def dh(im):
    g = im.convert("L").resize((24, 10), Image.LANCZOS)
    v = np.asarray(g, dtype=np.int16)
    return (v[:, 1:] > v[:, :-1]).reshape(-1)


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    keep = []
    for r in rows:
        x0, y0, x1, y1 = (float(r[k]) for k in ("x0", "y0", "x1", "y1"))
        if (x1 - x0) > 0.34 or (y1 - y0) > 0.20 or (x1 - x0) < 0.02:
            continue
        if int(r["图数"]) < 3:
            continue
        d = os.path.join(ROOT, r["rid"])
        if not os.path.isdir(d):
            continue
        hs = []
        for fn in os.listdir(d)[:80]:
            p = os.path.join(d, fn)
            try:
                im = Image.open(p); im.load()
                W, H = im.size
                box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
                if box[2] - box[0] < 8 or box[3] - box[1] < 6:
                    continue
                hs.append(dh(im.crop(box)))
            except Exception:
                continue
        if len(hs) < 3:
            continue
        ref = hs[0]
        same = sum(1 for h in hs if int((h != ref).sum()) <= 14)
        rate = same / float(len(hs))
        if rate >= 0.80:
            keep.append([r["rid"], r["角"], int(r["图数"]), len(hs), round(rate, 2),
                         r["x0"], r["y0"], r["x1"], r["y1"], r["样例文件"]])
    keep.sort(key=lambda x: -x[2])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "角", "簇图数", "抽检数", "一致率", "x0", "y0", "x1", "y1", "样例"])
        w.writerows(keep)
    print("确认簇", len(keep), "资源", len({k[0] for k in keep}))
    for k in keep[:20]:
        print(k)


if __name__ == "__main__":
    main()
