# -*- coding: utf-8 -*-
import os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
p=r'E:\jin\netclass\data\media\16811\p16811_002.png'
im=Image.open(p); print('size',im.size,'bytes',os.path.getsize(p))
im=im.convert('RGB'); w,h=im.size
if h<200: im=im.resize((w*3,h*3), Image.LANCZOS)
im.save(r'E:\jin\netclass\data\export\1255674_img.png')
print(r'E:\jin\netclass\data\export\1255674_img.png', im.size)
