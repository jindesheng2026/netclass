"""角落彩色 logo 检测：白底黑白图纸上，机构角标是唯一成片的彩色。

判据（比"固定坐标"稳）：
  1) 整图以近白为主（白像素占比 >= 50%），排除照片/彩图；
  2) 四个角各取 28% x 28% 的方块，块内"彩色"像素（RGB 三通道极差 > 45 且有一定饱和度）占比；
  3) 某角彩色占比 >= 2.5% 且 该角彩色像素数 >= 120，判为角标候选。

用法：
  python tools/scan_corner_logo.py --test     # 只跑 media_bak/16935 验证判据
  python tools/scan_corner_logo.py            # 全库被引用图扫描
"""
import os, sys, csv, re, sqlite3, multiprocessing as mp
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

DB = r"E:\jin\netclass\data\app.db"
ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\角标logo_命中.csv"
CORNERS = ("tl", "tr", "bl", "br")


def color_stats(im):
    w, h = im.size
    im = im.convert("RGB")
    if max(w, h) > 260:
        r = 260.0 / max(w, h)
        im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.BILINEAR)
    a = np.asarray(im, dtype=np.int16)
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    sat = mx - mn
    white = (mn >= 215)
    col = (sat > 45) & (mx > 60) & ~white
    return a, white, col


def corner_ratios(col, white, w, h):
    cw, ch = max(1, int(w * 0.28)), max(1, int(h * 0.28))
    boxes = {
        "tl": (0, 0, cw, ch),
        "tr": (w - cw, 0, w, ch),
        "bl": (0, h - ch, cw, h),
        "br": (w - cw, h - ch, w, h),
    }
    out = {}
    for k, (x0, y0, x1, y1) in boxes.items():
        c = col[y0:y1, x0:x1]
        out[k] = (float(c.mean()), int(c.sum()), int(cw), int(ch))
    return out


def inspect(path):
    try:
        im = Image.open(path)
        im.load()
    except Exception:
        return None
    w, h = im.size
    if w < 260 or h < 120:
        return None
    try:
        a, white, col = color_stats(im)
    except Exception:
        return None
    hh, ww = col.shape
    wr = float(white.mean())
    cr = float(col.mean())
    if wr < 0.45 or cr > 0.30:
        return None
    if col.sum() < 150:
        return None
    cs = corner_ratios(col, white, ww, hh)
    best = max(cs.items(), key=lambda kv: kv[1][1])
    if best[1][0] < 0.025 or best[1][1] < 90:
        return None
    return dict(w=w, h=h, white=round(wr, 3), color=round(cr, 3),
                corner=best[0], cshare=round(best[1][0], 4), cpx=best[1][1])


def refs():
    c = sqlite3.connect(DB)
    seen = set()
    out = []
    for rid, stem in c.execute("SELECT resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%'"):
        for name in re.findall(r"【IMG:([^】]+)】", stem or ""):
            base = re.sub(r"\.(wmf|emf)$", ".png", name, flags=re.I)
            k = (rid, base)
            if k in seen:
                continue
            seen.add(k)
            out.append(k)
    return out


def work(item):
    rid, fn = item
    p = os.path.join(ROOT, str(rid), fn)
    if not os.path.exists(p):
        return None
    r = inspect(p)
    if not r:
        return None
    return [rid, fn, r["w"], r["h"], r["white"], r["color"], r["corner"], r["cshare"], r["cpx"]]


def main():
    if "--test" in sys.argv:
        d = os.path.join(r"E:\jin\netclass\data\media_bak", "16935")
        for fn in sorted(os.listdir(d)):
            p = os.path.join(d, fn)
            r = inspect(p)
            print(("HIT " if r else "--- ") + fn, r or "")
        return
    items = refs()
    print("被引用图（去重）:", len(items), flush=True)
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
        w.writerow(["rid", "file", "w", "h", "白占比", "彩占比", "角", "角内彩占比", "角内彩像素"])
        w.writerows(hits)
    print("已写", OUT)


if __name__ == "__main__":
    main()
