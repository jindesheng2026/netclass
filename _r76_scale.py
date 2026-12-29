# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
n_img=c.execute("SELECT COUNT(*) FROM questions WHERE images IS NOT NULL AND images NOT IN ('[]','')").fetchone()[0]
print("带图题",n_img)
# 统计图名宽高无法从DB得；先数媒体目录文件量
md=r"data\media"
tot=0
for d in os.listdir(md):
    try: tot+=len(os.listdir(os.path.join(md,d)))
    except: pass
print("媒体文件约",tot)
c.close()
