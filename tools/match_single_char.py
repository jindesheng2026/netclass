"""字形匹配：判断小图里是不是单个汉字（宋体模板），用于找出被切成图的大字。

PDF 里某个字用了异常字体时会被切成独立图片，页面上显示为一个明显
大于正文的字（如 #1295203 的"的"）。这里不依赖 OCR 服务，直接把候选图与
宋体渲染的常用汉字做灰度特征比对。
"""
import os, csv, sys
import numpy as np
from PIL import Image, ImageFont, ImageDraw

ROOT = r"E:\jin\netclass\data\media"
CAND = r"E:\jin\netclass\data\export\单字图_候选.csv"
OUT = r"E:\jin\netclass\data\export\单字图_识别.csv"
FONT = r"C:\Windows\Fonts\simsun.ttc"

CHARS = ("的了是在和有为与及其中个之以于而或若将把被使得地不也就都还又"
         "如图所示甲乙丙丁戊己庚辛壬癸角边点线面体长宽高多少"
         "上下左右前后内外正负大小一二三四五六七八九十"
         "已知求证解设当且仅存在任意每各该此这那些")
CHARS = "".join(dict.fromkeys(CHARS))

N = 16

def feat_from_image(im):
    g = im.convert("L")
    a = np.array(g, dtype=np.uint8)
    mask = a < 200
    if mask.sum() < 20:
        return None
    ys, xs = np.where(mask)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im2 = Image.fromarray(a).resize((N * 4, N * 4), Image.LANCZOS)
    v = np.array(im2, dtype=np.float32)
    v = (200.0 - v).clip(0) / 200.0
    v = v.reshape(N, 4, N, 4).mean(axis=(1, 3)).reshape(-1)
    n = np.linalg.norm(v)
    return v / n if n > 0 else None

def build_templates():
    font = ImageFont.truetype(FONT, 96)
    out = {}
    for ch in CHARS:
        img = Image.new("L", (160, 160), 255)
        d = ImageDraw.Draw(img)
        d.text((20, 10), ch, font=font, fill=0)
        f = feat_from_image(img)
        if f is not None:
            out[ch] = f
    return out

def main():
    tpl = build_templates()
    chars = list(tpl)
    M = np.stack([tpl[c] for c in chars])
    rows = list(csv.DictReader(open(CAND, encoding="utf-8-sig")))
    print("候选", len(rows), "模板", len(chars))
    res = []
    for i, r in enumerate(rows, 1):
        p = os.path.join(ROOT, r["rid"], r["file"])
        try:
            f = feat_from_image(Image.open(p))
        except Exception:
            continue
        if f is None:
            continue
        s = M @ f
        order = np.argsort(-s)
        best, second = s[order[0]], s[order[1]]
        res.append([r["rid"], r["file"], r["w"], r["h"], r["bytes"],
                    chars[order[0]], round(float(best), 4), round(float(best - second), 4),
                    r["question_ids"]])
        if i % 20000 == 0:
            print("处理", i, flush=True)
    res.sort(key=lambda x: -x[6])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "w", "h", "bytes", "字", "相似度", "领先度", "question_ids"])
        w.writerows(res)
    hi = [x for x in res if x[6] >= 0.80 and x[7] >= 0.03]
    print("总", len(res), "高置信", len(hi))
    from collections import Counter
    print(Counter(x[5] for x in hi).most_common(20))

if __name__ == "__main__":
    main()
