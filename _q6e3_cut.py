# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
from PIL import Image, ImageChops
def trim(im):
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda x: 255 if x > 8 else 0)
    bb = diff.getbbox()
    return im.crop(bb) if bb else im

def pad_ratio(im, target_max=2.2, target_min=1.3):
    w, h = im.size
    r = w / float(h)
    if r > target_max:
        nh = int(w / target_max)
        canvas = Image.new("RGB", (w, nh), (255, 255, 255))
        canvas.paste(im, (0, (nh - h) // 2))
        return canvas
    if r < target_min:
        nw = int(h / target_min)
        canvas = Image.new("RGB", (nw, h), (255, 255, 255))
        canvas.paste(im, ((nw - w) // 2, 0))
        return canvas
    return im

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2084357").fetchone()[0]
doc = fitz.open(path)
pg = doc[14]
MED = r"E:\jin\netclass\data\media\732779"
CLIPS = {
    "q2084357_def.png": fitz.Rect(291, 273, 320, 311),
    "q2084357_expr.png": fitz.Rect(17, 305, 97, 333),
}
for fn, clip in CLIPS.items():
    pix = pg.get_pixmap(dpi=400, clip=clip)
    raw = os.path.join(MED, "_raw_" + fn)
    pix.save(raw)
    im = Image.open(raw).convert("RGB")
    im = trim(im)
    im = pad_ratio(im)
    out = os.path.join(MED, fn)
    im.save(out)
    print(fn, im.size, "比例 %.2f" % (im.size[0] / float(im.size[1])))
doc.close()
