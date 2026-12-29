# -*- coding: utf-8 -*-
import zipfile, re, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
p=r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题（11-15）】\专项11-三角形的外角-专题训练.docx"
import os
print("exists", os.path.exists(p))
z=zipfile.ZipFile(p)
xml=z.read("word/document.xml").decode("utf-8", errors="replace")
# 按段落切
paras=re.split(r"</w:p>", xml)
def text(para):
    return "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", para, re.S))
for i,para in enumerate(paras):
    t=text(para)
    if ("边数" in t) or ("十" in t and ("多边形" in t or "边形" in t)):
        # 保留下划线标记
        u="".join(re.findall(r"<w:u[^>]*>", para))
        print(f"[{i}] {t!r}  u={u[:40]}")
z.close()
