import os
from PIL import Image
for p in (r"E:\jin\netclass\data\media\735723\p735723_044.png",
          r"E:\jin\netclass\images\735723\p735723_044.png",
          r"E:\jin\netclass\static\media\735723\p735723_044.png"):
    if os.path.exists(p):
        im = Image.open(p); print(p, im.size, "%.1f KB" % (os.path.getsize(p)/1024.0), "mtime", os.path.getmtime(p))
    else:
        print(p, "不存在")
