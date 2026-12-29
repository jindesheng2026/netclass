# -*- coding: utf-8 -*-
import sqlite3, os, shutil, datetime
from PIL import Image
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,images,stem FROM questions WHERE id=1562636").fetchone()
print("before",r["id"],r["images"])
MEDIA=r"data\media\512881"
bakdir=os.path.join(MEDIA,"_bak"); os.makedirs(bakdir,exist_ok=True)
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
clean=r"data\export\_r76_x159.jpeg"
for fn in ("p512881_p10_1.png",):
    old=os.path.join(MEDIA,fn)
    if os.path.exists(old):
        shutil.copy2(old,os.path.join(bakdir,f"{fn}.{ts}.png.bak"))
    im=Image.open(clean).convert("RGB"); im.save(old,"PNG")
    c.execute("INSERT INTO _r76_bak VALUES(?,?,?,?,?)",(r["id"],"media",os.path.join(bakdir,f"{fn}.{ts}.png.bak"),old,ts))
    print("replaced",fn,im.size)
c.commit(); c.close()
