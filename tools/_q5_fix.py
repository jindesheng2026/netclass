import os, sys, shutil, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np

p = r"data\media\732123\p732123_p1_2.png"
bakdir = r"data\backup\imgs_1859701"
os.makedirs(bakdir, exist_ok=True)
shutil.copy2(p, os.path.join(bakdir, "p732123_p1_2.png"))

im = Image.open(p).convert("RGB")
a = np.asarray(im)
h = a.shape[0]
# 找浅灰底（241 左右）起始行
cut = h
for y in range(h):
    m = a[y].mean()
    if 232 <= m <= 246:
        cut = y
        break
print("裁切点 y =", cut, " / 原高", h)
new = im.crop((0, 0, im.width, cut))
new.save(p)
print("新尺寸", new.size)

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
old = c.execute("SELECT images FROM questions WHERE id=?", (1859701,)).fetchone()["images"]
imgs = json.loads(old or "[]")
drop = "p732123_p2_2.png"
if drop in imgs:
    imgs.remove(drop)
c.execute("UPDATE questions SET images=? WHERE id=?", (json.dumps(imgs, ensure_ascii=False), 1859701))
c.commit()
print("images 原:", old)
print("images 新:", json.dumps(imgs, ensure_ascii=False))
json.dump([{"id": 1859701, "images": old, "img_bak": os.path.join(bakdir, "p732123_p1_2.png")}],
          open(r"data/backup/用户报1859701_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S"), "w", encoding="utf-8"),
          ensure_ascii=False)
c.close()
