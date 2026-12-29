# -*- coding: utf-8 -*-
import os,sys
from PIL import Image
d=r'E:\jin\netclass\data\media\736018'
for f in sorted(os.listdir(d)):
    if f.startswith('p736018_p46'):
        p=os.path.join(d,f)
        try:
            im=Image.open(p); w,h=im.size
            print(f, im.size, 'ratio=%.2f'%(w/h), os.path.getsize(p))
        except Exception as e:
            print(f,'ERR',e)
