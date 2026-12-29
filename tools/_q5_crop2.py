import os, shutil
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np
src = r"data\backup\imgs_1859701\p732123_p1_2.png"
dst = r"data\media\732123\p732123_p1_2.png"
shutil.copy2(src, dst)
im = Image.open(dst).convert("RGB")
a = np.asarray(im)
h = a.shape[0]
print("恢复后尺寸", im.size)

# 连续灰底带：每行 mean 在 232..246 视为灰底；找最长连续段的起点
grey = [232 <= a[y].mean() <= 246 for y in range(h)]
best = (0, 0, 0)  # len, start, end
i = 0
while i < h:
    if grey[i]:
        j = i
        while j < h and grey[j]:
            j += 1
        if j - i > best[0]:
            best = (j - i, i, j)
        i = j
    else:
        i += 1
print("最长连续灰带: 长度 %d, 从 y=%d 到 y=%d" % best)
cut = best[1] if best[0] >= 60 else h
print("采用裁切点:", cut)
if cut < h:
    im.crop((0, 0, im.width, cut)).save(dst)
    print("新尺寸", Image.open(dst).size)
else:
    print("未裁")
