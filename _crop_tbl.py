# -*- coding: utf-8 -*-
from PIL import Image
p=r'E:\jin\netclass\data\export\图表解析_1964052_20261214.png'
im=Image.open(p).convert('RGB')
w,h=im.size
px=im.load()
last=0
for y in range(h-1,-1,-1):
    row_nonwhite=any(px[x,y]!=(255,255,255) for x in range(0,w,7))
    if row_nonwhite:
        last=y; break
im.crop((0,0,w,min(h,last+40))).save(p)
print('裁剪后',Image.open(p).size)
