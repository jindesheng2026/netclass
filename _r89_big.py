# -*- coding: utf-8 -*-
from PIL import Image
import os
md=r"E:\jin\netclass\data\media\733699"
for n in ("193","195","196"):
    src=os.path.join(md,f"p733699_{n}.png")
    im=Image.open(src).convert("RGB")
    w,h=im.size
    im2=im.resize((w*8,h*8), Image.NEAREST)
    out=os.path.join(md,f"_r89_big_{n}.png")
    im2.save(out)
    print(n, im.size, "->", im2.size)
