# -*- coding: utf-8 -*-
from fontTools.ttLib import TTFont
for p in [r'C:\Windows\Fonts\msyh.ttc',r'C:\Windows\Fonts\simsun.ttc']:
    f=TTFont(p,fontNumber=0)
    cmap=f.getBestCmap()
    print(p.split("\\")[-1], {hex(c): (c in cmap) for c in (0x00B2,0x00B3,0x00B9,0x2070,0x2074,0x2079,0x207F,0x2090)})
