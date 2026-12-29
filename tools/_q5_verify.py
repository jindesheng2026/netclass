import os, json
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np

def score(p):
    im = Image.open(p).convert("RGB")
    a = np.asarray(im); h, w, _ = a.shape
    seg = a[int(h * 0.55):]
    grey = ((seg.mean(axis=2) >= 230) & (seg.mean(axis=2) <= 248)).mean()
    red = ((seg[:, :, 0] > 130) & (seg[:, :, 1] < 120) & (seg[:, :, 2] < 120)).sum()
    return (round(float(grey), 3), int(red), round(float(seg.mean()), 1), (w, h))

print("#1859701 原图(备份):", score(r"data\backup\imgs_1859701\p732123_p1_2.png"))
print("#1859701 现图(已裁):", score(r"data\media\732123\p732123_p1_2.png"))
for qid, rid, fn in json.load(open(r"data/_q5_ansimg_sample.json", encoding="utf-8"))[:8]:
    p = os.path.join(r"data\media", str(rid), fn)
    print("采样 #%s %s -> %s" % (qid, fn, score(p)))
