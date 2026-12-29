# -*- coding: utf-8 -*-
import zipfile, os, re, io
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\鲁教版（五四制）\【鲁教54】八上数学一课一练\4.2.1 旋转的定义与性质 同步练习.docx"
print("exists:",os.path.exists(src), os.path.getsize(src) if os.path.exists(src) else "")
z=zipfile.ZipFile(src)
names=z.namelist()
print("entries:",len(names))
media=[n for n in names if n.startswith("word/media/")]
print("media:",len(media))
doc=z.read("word/document.xml").decode("utf-8","ignore")
# 抽 w:t 文本
texts=re.findall(r'<w:t[^>]*>(.*?)</w:t>',doc)
full="".join(texts)
print("document.xml 文本长度:",len(full))
print("="*40)
print(full[:2500])
