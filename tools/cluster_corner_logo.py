"""从角标候选里聚出"图章式重复水印"：同一资源、同一角、位置重合的彩色块。

单张图角落有彩色，多半是插图；机构 logo 会在同一份卷子的每张图上重复盖在
同一个位置，所以要求同资源同角至少 3 张、中心坐标偏差在 6% 以内。

输入  data/export/角标logo_命中.csv
输出  data/export/角标logo_资源聚类.csv   每行一个(资源,角)簇
"""
import os, csv, json, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
SRC = r"E:\jin\netclass\data\export\角标logo_命中.csv"
OUT = r"E:\jin\netclass\data\export\角标logo_资源聚类.csv"


def colmask(im, maxside=380):
    w, h = im.size
    im = im.convert("RGB")
    if max(w, h) > maxside:
        r = maxside / float(max(w, h))
        im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.BILINEAR)
    a = np.asarray(im, dtype=np.int16)
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    col = ((mx - mn) > 45) & (mx > 60) & (mn < 215)
    return col, w, h


def corner_box(col, corner, frac=0.30):
    hh, ww = col.shape
    cw, ch = max(1, int(ww * frac)), max(1, int(hh * frac))
    if corner == "tl":
        x0, y0 = 0, 0
    elif corner == "tr":
        x0, y0 = ww - cw, 0
    elif corner == "bl":
        x0, y0 = 0, hh - ch
    else:
        x0, y0 = ww - cw, hh - ch
    sub = col[y0:y0 + ch, x0:x0 + cw]
    ys, xs = np.where(sub)
    if len(xs) < 60:
        return None
    bx0, bx1 = xs.min() + x0, xs.max() + x0
    by0, by1 = ys.min() + y0, ys.max() + y0
    return dict(x0=bx0 / ww, y0=by0 / hh, x1=bx1 / ww, y1=by1 / hh,
                px=int(len(xs)))


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    groups = collections.defaultdict(list)
    for r in rows:
        p = os.path.join(ROOT, r["rid"], r["file"])
        try:
            im = Image.open(p); im.load()
            col, w, h = colmask(im)
        except Exception:
            continue
        b = corner_box(col, r["角"])
        if not b:
            continue
        b["file"] = r["file"]; b["w"] = w; b["h"] = h; b["corner"] = r["角"]
        groups[(r["rid"], r["角"])].append(b)
    print("候选组", len(groups))
    out = []
    for (rid, corner), items in groups.items():
        if len(items) < 3:
            continue
        # 以中心点做贪心聚类
        items.sort(key=lambda d: -d["px"])
        used = [False] * len(items)
        for i, a in enumerate(items):
            if used[i]:
                continue
            cx = (a["x0"] + a["x1"]) / 2
            cy = (a["y0"] + a["y1"]) / 2
            grp = [a]; used[i] = True
            for j in range(i + 1, len(items)):
                if used[j]:
                    continue
                b = items[j]
                bx = (b["x0"] + b["x1"]) / 2
                by = (b["y0"] + b["y1"]) / 2
                if abs(bx - cx) < 0.06 and abs(by - cy) < 0.06:
                    grp.append(b); used[j] = True
            if len(grp) < 3:
                continue
            x0 = float(np.median([g["x0"] for g in grp]))
            y0 = float(np.median([g["y0"] for g in grp]))
            x1 = float(np.median([g["x1"] for g in grp]))
            y1 = float(np.median([g["y1"] for g in grp]))
            out.append([rid, corner, len(grp), round(x0, 4), round(y0, 4),
                        round(x1, 4), round(y1, 4), grp[0]["file"]])
    out.sort(key=lambda r: -r[2])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "角", "图数", "x0", "y0", "x1", "y1", "样例文件"])
        w.writerows(out)
    print("成簇", len(out), "涉及资源", len({r[0] for r in out}))
    for r in out[:25]:
        print(r)


if __name__ == "__main__":
    main()
