import sys
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image
import numpy as np
d = r"E:\jin\netclass\data\media\14778"
for f in ["p14778_031.png","p14778_032.png","p14778_037.png","p14778_041.png","p14778_216.png","p14778_024.png","p14778_011.png","p14778_047.png"]:
    im = Image.open(d + "\\" + f).convert("L")
    a = np.asarray(im)
    ink = (a < 160).mean()
    # 前景像素中，暗到 60 以下的比例（粗体字更实）
    solid = (a < 60).mean()
    print("%-18s %sx%s  ink=%.3f solid=%.3f" % (f, im.width, im.height, ink, solid))
