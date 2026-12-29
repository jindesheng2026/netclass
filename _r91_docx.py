# -*- coding: utf-8 -*-
import zipfile, re, os
os.chdir(r"E:\jin\netclass")
path=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\广东省深圳市福田区福田区莲花中学2021年八年级下学期开学考试数学试题（原卷版）.docx"
z=zipfile.ZipFile(path)
xml=z.read("word/document.xml").decode("utf-8","ignore")
paras=re.split(r"</w:p>", xml)
for i,p in enumerate(paras[7:16], start=7):
    txt="".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p))
    print(i, "|", repr(txt))
# 列媒体目录里该卷 wmf 名
z.close()
