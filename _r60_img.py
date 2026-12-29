# -*- coding: utf-8 -*-
import os, sys, sqlite3
from PIL import Image
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
md=r"data\media\26151"
for f in ["p26151_013.png","p26151_014.png"]:
    fp=os.path.join(md,f)
    if os.path.exists(fp):
        im=Image.open(fp); print(f, im.size, "w/h=%.3f"%(im.size[0]/im.size[1]), os.path.getsize(fp))
    else:
        print(f,"缺失")
c=sqlite3.connect(r"data\app.db",timeout=900)
print(c.execute("SELECT path,name FROM resources WHERE id=26151").fetchone())
c.close()
