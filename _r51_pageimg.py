# -*- coding: utf-8 -*-
import pdfplumber, os
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教（五四制）\【沪教54】八上数学一课一练-新版\21.2.2 因式分解法（分层练习）.pdf"
out=r"E:\jin\netclass\data\export"
with pdfplumber.open(p) as pdf:
    for i in (1,12):
        im=pdf.pages[i].to_image(resolution=170)
        fp=os.path.join(out,f"_r51_p{i+1}.png"); im.save(fp); print(fp)
