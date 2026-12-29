# -*- coding: utf-8 -*-
from PIL import Image
import os
os.chdir(r"E:\jin\netclass\data\media\512881\_bak")
for f in os.listdir("."):
    im=Image.open(f); print(f, im.size, "h/w",round(im.size[1]/im.size[0],2))
