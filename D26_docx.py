# -*- coding: utf-8 -*-
import os, sys, zipfile, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT)
p=r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\月考\精品解析：广东省深圳市龙岗区平安里学校2023-2024学年七年级上学期第一次月考数学试题（解析版）.docx'
print("exists",os.path.exists(p))
z=zipfile.ZipFile(p)
media=[n for n in z.namelist() if n.startswith('word/media/')]
print("media",len(media))
for m in media[:30]:
    print(" ",m,z.getinfo(m).file_size)
doc=z.read('word/document.xml').decode('utf-8',errors='ignore')
# 找第2120179 对应题：题干含罗浮山/黄金周? 用库内题干
import sqlite3
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT stem,images,answer,analysis FROM questions WHERE id=2120179").fetchone()
print("STEM:",r[0][:120])
print("IMAGES:",r[1])
print("ANS:",r[2][:60])
db.close()
