"""按 (资源,宽,高) 找"重复的 logo 条"：同尺寸、同图案、且不含正文。

正文图不会有一模一样的尺寸+图案重复 5 次以上；机构 logo 条会。
输出 data/export/logo条族.csv，每行一族。
"""
import os, csv, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
SRC = r"E:\jin\netclass\data\export\图内水印条_命中.csv"
OUT = r"E:\jin\netclass\data\export\logo条族.csv"


def stats(p):
    im = Image.open(p); im.load()
    im = im.convert("RGB")
    w, h = im.size
    a = np.asarray(im.resize((min(w, 320), max(1, int(h * min(w, 320) / max(1, w))))), dtype=np.int16)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mx = np.maximum(np.maximum(R, G), B)
    mn = np.minimum(np.minimum(R, G), B)
    black = float(((mx < 110) & ((mx - mn) < 40)).mean())
    col = float(((mx - mn) > 50).mean())
    g = im.convert("L").resize((24, 8), Image.LANCZOS)
    v = np.asarray(g, dtype=np.int16)
    dh = (v[:, 1:] > v[:, :-1]).reshape(-1)
    return w, h, black, col, dh


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    groups = collections.defaultdict(list)
    for r in rows:
        p = os.path.join(ROOT, r["rid"], r["file"])
        try:
            w, h, blk, col, dh = stats(p)
        except Exception:
            continue
        if w / max(1, h) < 1.8 or blk > 0.05 or col < 0.05:
            continue
        groups[(r["rid"], w, h)].append((r["file"], blk, col, dh))
    out = []
    for (rid, w, h), items in groups.items():
        if len(items) < 3:
            continue
        ref = items[0][3]
        same = sum(1 for it in items if int((it[3] != ref).sum()) <= 10)
        rate = same / float(len(items))
        if rate < 0.75:
            continue
        out.append([rid, w, h, len(items), round(rate, 2),
                    round(sum(x[1] for x in items) / len(items), 3),
                    round(sum(x[2] for x in items) / len(items), 3),
                    items[0][0]])
    out.sort(key=lambda x: -x[3])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["rid", "w", "h", "图数", "一致率", "黑占比", "彩占比", "样例"])
        wr.writerows(out)
    print("族", len(out), "资源", len({x[0] for x in out}), "图", sum(x[3] for x in out))
    for x in out[:20]:
        print(x)


if __name__ == "__main__":
    main()
