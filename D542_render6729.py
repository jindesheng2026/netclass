# -*- coding: utf-8 -*-
import fitz, os
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\北师大版\【北师】八上数学一课一练-新版\2.2 平方根与立方根（分层练习）.pdf"
doc=fitz.open(p)
out=r'E:\jin\netclass\scratch\D542'; os.makedirs(out,exist_ok=True)
for i in (1,13):
    pg=doc[i]; pix=pg.get_pixmap(dpi=200)
    fp=os.path.join(out,f'6729_p{i}.png'); pix.save(fp); print(fp)
