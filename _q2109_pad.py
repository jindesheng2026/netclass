# -*- coding: utf-8 -*-
from PIL import Image
import os
MED = r"E:\jin\netclass\data\media\742728"
CAN = 520
for i in (1, 2, 3):
    fn = os.path.join(MED, "p742728_p6_q%d.png" % i)
    im = Image.open(fn).convert("RGB")
    w, h = im.size
    s = min(CAN / float(w), CAN / float(h))
    im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
    canvas = Image.new("RGB", (CAN, CAN), "white")
    canvas.paste(im, ((CAN - im.width) // 2, (CAN - im.height) // 2))
    canvas.save(fn)
    print("图%d 782 %dx%d → %dx%d" % (i, w, h, canvas.width, canvas.height))
