# -*- coding: utf-8 -*-
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import os, sqlite3, json
MEDIA = r"E:\jin\netclass\data\media"
rid = 738497
src = os.path.join(MEDIA, str(rid), "p738497_p10_2.png")
im = Image.open(src).convert("RGB")
W, H = im.size
out = os.path.join(MEDIA, str(rid), "p738497_p10_2a.png")
im.crop((0, 0, W, int(H * 0.78))).save(out)
print("裁出", out, im.size, "->", Image.open(out).size)

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select stem, images, answer from questions where id=1965994").fetchone()
stem = r[0]
stem = stem.replace("【IMG:p738497_p10_2.png】", "【IMG:p738497_p10_2a.png】")
stem = stem.replace("【IMG:p738497_p11_2.png】", "")     # 菱形图属下一题
stem = stem.replace("  ", " ").strip()
imgs = json.loads(r[1]) if r[1] else []
imgs = ["p738497_p10_2a.png"]
c.execute("update questions set stem=?, images=? where id=1965994", (stem, json.dumps(imgs, ensure_ascii=False)))
c.commit()
print("新题干:", stem)
