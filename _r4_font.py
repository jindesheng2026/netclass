# -*- coding: utf-8 -*-
import sys
from fontTools.ttLib import TTFont
cands=[r"C:\Windows\Fonts\msyh.ttc",r"C:\Windows\Fonts\simsun.ttc",r"C:\Windows\Fonts\simhei.ttf",r"C:\Windows\Fonts\cambria.ttc",r"C:\Windows\Fonts\seguisb.ttf",r"C:\Windows\Fonts\arial.ttf"]
need=[0x2074,0x2076,0x00B9,0x00B2,0x00B3,0x2083]
for p in cands:
    try:
        f=TTFont(p,fontNumber=0)
        cm=set()
        for tb in f["cmap"].tables: cm|=set(tb.cmap.keys())
        print(p.split("\\")[-1], [hex(n) for n in need if n in cm], "缺", [hex(n) for n in need if n not in cm])
    except Exception as e: print(p,"err",e)
