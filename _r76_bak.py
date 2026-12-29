# -*- coding: utf-8 -*-
import sqlite3, os, shutil, datetime, json
os.chdir(r"E:\jin\netclass"); sys_p=None
MEDIA=r"data\media\512881"
old=os.path.join(MEDIA,"p512881_p2_3.png")
bakdir=os.path.join(MEDIA,"_bak")
os.makedirs(bakdir,exist_ok=True)
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
shutil.copy2(old,os.path.join(bakdir,f"p512881_p2_3.{ts}.png.bak"))

# 用干净坐标系替换
clean=r"data\export\_r76_x70.jpeg"
# 转 png 保持命名/引用不变
from PIL import Image
im=Image.open(clean).convert("RGB")
im.save(old,"PNG")
print("replaced",im.size)

# DB 备份表记录
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r76_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
c.execute("INSERT INTO _r76_bak VALUES(?,?,?,?,?)",(1562612,"images",'["p512881_p2_3.png"]','["p512881_p2_3.png"]',ts))
c.execute("INSERT INTO _r76_bak VALUES(?,?,?,?,?)",(1562612,"media",os.path.join(bakdir,f"p512881_p2_3.{ts}.png.bak"),old,ts))
c.commit(); c.close()
print("bak recorded")
