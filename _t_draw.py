import pymupdf
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\冀教版\【冀教】八上数学一课一练-新版\15.1 二次根式（分层练习）.pdf"
d=pymupdf.open(p); pg=d[1]
ds=pg.get_drawings()
print("drawings:",len(ds))
for i,g in enumerate(ds):
    bb=g["rect"]
    if 700 < bb.y0 < 780:
        print(i,"type",g["type"],"bbox",[round(v,1) for v in bb],"items",[(it[0],) for it in g["items"]][:6])
