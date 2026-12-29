import pymupdf, unicodedata
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\冀教版\【冀教】八上数学一课一练-新版\15.1 二次根式（分层练习）.pdf"
d=pymupdf.open(p); pg=d[1]
raw=pg.get_text("rawdict")
for bi,blk in enumerate(raw["blocks"]):
    if blk.get("type")!=0: continue
    for li,ln in enumerate(blk.get("lines",[])):
        txt="".join(c["c"] for s in ln["spans"] for c in s["chars"])
        if "2024" in txt or "2025" in txt or "m" in txt:
            print("### line",bi,li,repr(txt))
            for s in ln["spans"]:
                print("  font=%-22s size=%.1f bbox=%s"%(s["font"],s["size"],[round(v,1) for v in s["bbox"]]))
                print("   chars:",[(c["c"],hex(ord(c["c"])) if ord(c["c"])>127 else c["c"]) for c in s["chars"]][:20])
