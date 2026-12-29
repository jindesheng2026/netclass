import pymupdf as fitz, re
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P)
for flag in ("","text"):
    pg=d[11]
    t=pg.get_text("text", sort=True) if flag else pg.get_text()
    print("="*40, "sort" if flag else "raw")
    print(t[:600])
