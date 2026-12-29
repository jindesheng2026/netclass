import os
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np
p = r"data\media\732123\p732123_p1_2.png"
im = Image.open(p).convert("RGB")
a = np.asarray(im)
h, w, _ = a.shape
print("h,w", h, w)
# 逐行：左边缘 20px 的平均色 + 红色像素数
half = w // 2
for y in range(0, h, 20):
    row = a[y]
    red = ((row[:, 0] > 140) & (row[:, 1] < 110) & (row[:, 2] < 110)).sum()
    avg = row.mean(axis=0).astype(int)
    print(y, "avg", tuple(avg), "red", red)
