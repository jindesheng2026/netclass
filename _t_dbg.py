import pymupdf
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\冀教版\【冀教】八上数学一课一练-新版\15.1 二次根式（分层练习）.pdf"
d=pymupdf.open(p); pg=d[1]
raw=pg.get_text("rawdict")
for blk in raw["blocks"]:
    if blk.get("type")!=0: continue
    for ln in blk["lines"]:
        for sp in ln["spans"]:
            y=sp["bbox"][1]
            if 730<y<760:
                print("font",sp["font"],"size",round(sp["size"],1),"bbox",[round(v,1) for v in sp["bbox"]])
                print("  ",[ (c["c"], hex(ord(c["c"])) if ord(c["c"])>126 else c["c"]) for c in sp["chars"]])
