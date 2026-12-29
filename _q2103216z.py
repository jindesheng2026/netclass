# -*- coding: utf-8 -*-
import os
from PIL import Image
src = r'E:\jin\netclass\data\media\742844\p742844_003.png'
im = Image.open(src).convert('RGB')
print('orig', im.size)
big = im.resize((im.width * 8, im.height * 8), Image.LANCZOS)
out = r'E:\jin\netclass\data\export\q2103216_003_zoom_20261214.png'
big.save(out)
print('saved', big.size)
