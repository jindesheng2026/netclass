"""把候选图按"机构横幅"归族：拿已知样本的条带做 dHash，比汉明距离。

横幅位置不统一（左上 logo、顶部居中大字、底部黄条），所以四个角各取一条
40%x18% 的带子都比较一次，取最小距离。
"""
import os, csv, json, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
SRC = r"E:\jin\netclass\data\export\图内水印条_命中.csv"
OUT = r"E:\jin\netclass\data\export\机构横幅_归族.csv"

SAMPLES = {
    "李忠义数学": ("27526", "p27526_025.png"),
    "曹老师数学": ("6283", "p6283_p4_5.png"),
    "跃哥数学": ("18331", "g18331_p2_7.png"),
    "乐学教育": ("45203", "p45203_p30_1.png"),
    "乐学培优": ("44184", "p44184_p27_1.png"),
    "学科网黄条": ("37548", "p37548_p2_5.png"),
}
SPOTS = ("tl", "tr", "bl", "br")


def strip(im, spot, fw=0.42, fh=0.18):
    w, h = im.size
    cw, ch = max(8, int(w * fw)), max(8, int(h * fh))
    if spot == "tl":
        box = (0, 0, cw, ch)
    elif spot == "tr":
        box = (w - cw, 0, w, ch)
    elif spot == "bl":
        box = (0, h - ch, cw, h)
    else:
        box = (w - cw, h - ch, w, h)
    return im.crop(box).convert("L").resize((32, 12), Image.LANCZOS)


def dhash(im):
    v = np.asarray(im, dtype=np.int16)
    return (v[:, 1:] > v[:, :-1]).reshape(-1)


def main():
    tpl = {}
    for name, (rid, fn) in SAMPLES.items():
        p = os.path.join(ROOT, rid, fn)
        im = Image.open(p)
        tpl[name] = {s: dhash(strip(im, s)) for s in SPOTS}
        print("模板", name, im.size)
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    out = collections.Counter()
    detail = []
    for r in rows:
        p = os.path.join(ROOT, r["rid"], r["file"])
        try:
            im = Image.open(p); im.load()
        except Exception:
            continue
        best = (99, "?", "?")
        for s in SPOTS:
            try:
                h = dhash(strip(im, s))
            except Exception:
                continue
            for name, tp in tpl.items():
                d = int((h != tp[s]).sum())
                if d < best[0]:
                    best = (d, name, s)
        if best[0] <= 12:
            out[best[1]] += 1
            detail.append([r["rid"], r["file"], best[1], best[2], best[0]])
    print("归族", out.most_common())
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "机构", "位置", "距离"])
        w.writerows(detail)
    print("已写", OUT, len(detail))


if __name__ == "__main__":
    main()
