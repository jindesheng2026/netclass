# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, io, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
from PIL import Image
d=os.path.join(config.DATA_DIR,'media','31777')
for f in ('p31777_579.jpeg','p31777_579.png'):
    fp=os.path.join(d,f)
    im=Image.open(fp); im.load()
    print(f,'size=',im.size,'mode=',im.mode,'bytes=',os.path.getsize(fp))
    g=im.convert('L')
    px=list(g.getdata())
    mn,mx=min(px),max(px)
    ink=sum(1 for p in px if p<200)/len(px)
    print('  灰度 min/max=%d/%d 墨迹(暗<200)=%.3f'%(mn,mx,ink))
# 找站点渲染引用的扩展名规则：看 app.py 如何把 IMG 占位映射到文件
