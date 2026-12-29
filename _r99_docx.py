# -*- coding: utf-8 -*-
import zipfile, re, os
p=r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\精品解析：广东省深圳市龙岗区2022-2023学年七年级下学期7月期末数学试题（解析版）.docx"
z=zipfile.ZipFile(p)
xml=z.read("word/document.xml").decode("utf-8","ignore")
# 段落切分
paras=re.split(r"</w:p>",xml)
def txt(px):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>",px))
hit=False
for i,px in enumerate(paras):
    t=txt(px)
    if "硬币" in t or "黑色区域" in t or "红绿灯" in t or ("必然事件" in t):
        hit=True
    if hit:
        if t.strip(): print(i,"|",t[:160])
    if hit and "故选" in t:
        break
