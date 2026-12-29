import pymupdf as fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf"
d=fitz.open(p)
print("页数", d.page_count)
for i,pg in enumerate(d):
    t=pg.get_text().strip().replace("\n"," ")
    print("="*30, "p", i+1, len(t))
    print(t[:220])
