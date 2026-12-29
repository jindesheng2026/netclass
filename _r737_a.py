import pymupdf as fitz, re
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P)
print("页数", d.page_count)
for i,pg in enumerate(d):
    t=pg.get_text().strip().replace("\n"," ")
    print("p%-2d %-4d %s" % (i+1, len(t), t[:110]))
