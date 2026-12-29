"""用已知机构 logo 样本做归一化互相关(NCC)，从扁条候选里挑同款。

样本：乐学教育、跃哥数学（其余机构样本不足，先不猜）。
只输出 NCC>=0.80 的，宁缺勿滥。
"""
import os, csv
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
CAND = r"E:\jin\netclass\data\export\纯logo条_候选.csv"
OUT = r"E:\jin\netclass\data\export\logo条_同款.csv"
SAMPLES = {
    "乐学教育": ("44184", "p44184_p5_1.png"),
    "跃哥数学": ("18331", "g18331_p2_7.png"),
}
W, H = 200, 56


def vec(p):
    im = Image.open(p); im.load()
    im = im.convert("L").resize((W, H), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32)
    a = a - a.mean()
    n = np.linalg.norm(a)
    return a / n if n > 1e-6 else None


def main():
    tpl = {}
    for k, (rid, fn) in SAMPLES.items():
        v = vec(os.path.join(ROOT, rid, fn))
        if v is not None:
            tpl[k] = v
    print("模板", list(tpl))
    rows = list(csv.DictReader(open(CAND, encoding="utf-8-sig")))
    out = []
    for r in rows:
        p = os.path.join(ROOT, r["rid"], r["file"])
        try:
            v = vec(p)
        except Exception:
            continue
        if v is None:
            continue
        for k, t in tpl.items():
            s = float((v * t).sum())
            if s >= 0.80:
                out.append([r["rid"], r["file"], k, round(s, 3), r["w"], r["h"]])
                break
    out.sort(key=lambda x: -x[3])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "机构", "NCC", "w", "h"])
        w.writerows(out)
    import collections
    print("同款", len(out), collections.Counter(x[2] for x in out).most_common())
    print("资源", len({x[0] for x in out}), collections.Counter(x[0] for x in out).most_common(8))


if __name__ == "__main__":
    main()
