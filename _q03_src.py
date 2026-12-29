import fitz
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习重难点题型清单\难点与新考法15圆中相关计算、切线、内切圆、阴影面积等问题（7大热考题型）.pdf"
doc = fitz.open(p)
print("pages", len(doc))
for i in (45, 46):
    page = doc[i]
    pix = page.get_pixmap(dpi=150)
    out = rf"E:\jin\netclass\data\export\_q03_p{i+1}.png"
    pix.save(out)
    print(out, pix.width, pix.height)
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            if any(k in t for k in ("纸杯","4.8","5.2","6cm","答案","外接圆")):
                print("  ", round(l["bbox"][1],1), round(l["bbox"][0],1), repr(t[:70]))
