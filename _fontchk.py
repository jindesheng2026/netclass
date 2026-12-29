# -*- coding: utf-8 -*-
from fontTools.ttLib import TTCollection, TTFont
paths=[r'C:\Windows\Fonts\msyh.ttc',r'C:\Windows\Fonts\msyhbd.ttc',r'C:\Windows\Fonts\simsun.ttc',r'C:\Windows\Fonts\seguisym.ttf',r'C:\Windows\Fonts\arial.ttf']
for p in paths:
    try:
        fonts=[TTFont(p,fontNumber=i) for i in range(len(TTCollection(p).fonts))] if p.lower().endswith('.ttc') else [TTFont(p)]
    except Exception as e:
        print(p,'ERR',e); continue
    for i,f in enumerate(fonts):
        cmap=f.getBestCmap() or {}
        has=[hex(c) for c in (0x2081,0x2082,0x2083,0x00B2,0x207B,0x00B9) if c in cmap]
        print(p.split('\\')[-1],i,f['name'].getDebugName(1),has)
