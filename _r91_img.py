# -*- coding: utf-8 -*-
import os, glob
from PIL import Image
os.chdir(r"E:\jin\netclass")
d=r"data\media\27264"
for fn in ["p27264_014.png","p27264_015.png","p27264_016.png","p27264_017.png","p27264_018.png","p27264_019.png","p27264_020.png"]:
    p=os.path.join(d,fn)
    if os.path.exists(p):
        im=Image.open(p); print(fn, im.size, im.mode, os.path.getsize(p),"B")
    else:
        print(fn,"MISSING")
# 目录里其他同前缀图尺寸参考
print("\n-- 目录内全部 png 尺寸概览 --")
for f in sorted(glob.glob(os.path.join(d,"*.png")))[:40]:
    try:
        im=Image.open(f); print(os.path.basename(f), im.size)
    except Exception as e:
        print(os.path.basename(f),"ERR",e)
