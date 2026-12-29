# -*- coding: utf-8 -*-
from PIL import Image
import os
p=r'E:\jin\netclass\data\media\51843\p51843_025.png'
im=Image.open(p)
print('size',im.size)
# 放大 3 倍保存
big=im.resize((im.width*3,im.height*3),Image.LANCZOS)
out=r'E:\jin\netclass\scratch\D36\cycle025_big.png'
big.save(out)
# 顶部黑点带裁剪
top=im.crop((0,0,im.width,int(im.height*0.45)))
top=top.resize((top.width*3,top.height*3),Image.LANCZOS)
top.save(r'E:\jin\netclass\scratch\D36\cycle025_top.png')
print('ok')
