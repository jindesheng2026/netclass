# -*- coding: utf-8 -*-
import pdfplumber, os
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\翼教版-新版\【翼教】八下数学一课一练-新版\20.4一次函数的应用（分层练习）.pdf"
out=r"E:\jin\netclass\data\export"
with pdfplumber.open(p) as pdf:
    for i in (3,22):  # p4, p23
        im=pdf.pages[i].to_image(resolution=170)
        fp=os.path.join(out,f"_r43_p{i+1}.png")
        im.save(fp)
        print(fp)
