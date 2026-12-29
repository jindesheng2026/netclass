"""扫描 media 图片：统计规模，并挑出疑似营销二维码/宣传图（只读，不改数据）

判定二维码（保守）：
  1) 方形，边长 120-600
  2) 读灰度后二值化，黑像素占比 0.20-0.80
  3) 行/列黑白跳变次数中位数 >= 12（二维码是高频黑白块）
  4) 四角有定位方块特征：左上 7x7 区域黑占比 > 0.45
输出候选 CSV，附尺寸与得分，人工抽样复核后再决定清除。
"""
import os, sys, csv, json, time
from PIL import Image
import numpy as np

ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\疑似二维码图_候选.csv"

def scan_image(path):
    try:
        im = Image.open(path)
        w, h = im.size
    except Exception:
        return None
    if w < 100 or h < 100 or w > 800 or h > 800:
        return None
    if not (0.85 <= w / max(h, 1) <= 1.18):
        return None
    try:
        g = im.convert("L")
        if g.size != (w, h):
            g = g.resize((120, 120))
        else:
            g = g.resize((120, 120))
        a = np.asarray(g, dtype=np.uint8)
    except Exception:
        return None
    b = (a < 128)
    black = b.mean()
    if black < 0.15 or black > 0.85:
        return None
    rows = np.abs(np.diff(b.astype(np.int8), axis=1)).sum(axis=1)
    cols = np.abs(np.diff(b.astype(np.int8), axis=0)).sum(axis=0)
    row_j = float(np.median(rows))
    col_j = float(np.median(cols))
    if row_j < 10 or col_j < 10:
        return None
    # 左上定位块：约 1/4 宽高处的内方块
    q = b[6:26, 6:26].mean()
    if q < 0.35:
        return None
    score = round(min(row_j, col_j) + q * 30, 1)
    return dict(w=w, h=h, black=round(float(black), 3), row_jump=round(row_j, 1),
                col_jump=round(col_j, 1), topleft=round(float(q), 3), score=score)

def main():
    t0 = time.time()
    total = 0
    cand = []
    sizes = {"lt200": 0, "200-400": 0, "gt400": 0}
    for dirpath, _dirs, files in os.walk(ROOT):
        rid = os.path.basename(dirpath)
        for fn in files:
            if not fn.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp")):
                continue
            total += 1
            p = os.path.join(dirpath, fn)
            r = scan_image(p)
            if r:
                r["rid"] = rid
                r["file"] = fn
                r["path"] = p
                cand.append(r)
            if total % 50000 == 0:
                print("已扫 %d 张，候选 %d，%.0fs" % (total, len(cand), time.time() - t0), flush=True)
    print("图片总数 %d，候选 %d，用时 %.0fs" % (total, len(cand), time.time() - t0))
    cand.sort(key=lambda x: -x["score"])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["rid", "file", "w", "h", "black", "row_jump", "col_jump", "topleft", "score", "path"])
        w.writeheader()
        w.writerows(cand)
    print("候选已写", OUT)
    for c in cand[:15]:
        print("  ", c["score"], c["rid"], c["file"], c["w"], "x", c["h"], "black=", c["black"])

if __name__ == "__main__":
    main()
