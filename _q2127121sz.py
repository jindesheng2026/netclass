# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
from PIL import Image
md=r'E:\jin\netclass\data\media\739557'
for n in (4,5,6,7,8,9):
    f=os.path.join(md,'p739557_p2_%d.png'%n)
    im=Image.open(f)
    print('p2_%d.png %dx%d'%(n,im.width,im.height))
print()
print('原卷 xref 尺寸: A=202x112  B=211x151  C=204x119  D=215x73')
