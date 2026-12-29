# -*- coding: utf-8 -*-
import fitz, os
ROOT=r'E:\jin\netclass'; sys_path=ROOT
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\沪教版\【沪教54】七下数学期末专题复习-25春\七下期末真题百题大通关（基础版）.pdf'
doc=fitz.open(p)
page=doc[1]
# 找含"17"和"非负整数"的块
d=page.get_text("dict")
for b in d["blocks"]:
    for l in b.get("lines",[]):
        t="".join(s["text"] for s in l["spans"])
        if "非负整数" in t or "17．" in t:
            print(round(l["bbox"][1],1),repr(t[:60]))
# 渲染整页
pix=page.get_pixmap(dpi=150)
out=r'E:\jin\netclass\scratch\D38\p1868851_p1.png'
os.makedirs(os.path.dirname(out),exist_ok=True)
pix.save(out); print('saved',out,pix.width,pix.height)
