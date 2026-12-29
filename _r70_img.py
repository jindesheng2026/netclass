# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import pdfplumber
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教（五四制）\【沪教54】八上数学一课一练-新版\19.2.6 科学记数法（分层练习）.pdf"
with pdfplumber.open(src) as pdf:
    p=pdf.pages[1]
    # 第10题大致 y 区间：找含"传播速度"的词
    words=p.extract_words()
    ys=[w['top'] for w in words if '传播速度' in w['text']]
    print("传播速度 top:",ys)
    im=p.to_image(resolution=150)
    out=r"E:\jin\netclass\data\export\_r70_p2.png"
    im.save(out)
    print("saved",out)
    # 看直线/矩形（填空横线）
    print("lines:",len(p.lines),"rects:",len(p.rects))
