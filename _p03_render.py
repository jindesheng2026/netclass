import fitz
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习讲练测（二）\微专题14 与圆有关的实际应用题.pdf"
doc = fitz.open(p)
print("pages", len(doc))
for i in (6,):
    page = doc[i]
    pix = page.get_pixmap(dpi=170)
    out = r"E:\jin\netclass\data\export\_p03_page7.png"
    pix.save(out)
    print(out, pix.width, pix.height)
    # 文本块带坐标
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            txt = "".join(s["text"] for s in l["spans"])
            if any(k in txt for k in ("胶皮", "128", "16", "32", "A．", "B．", "C．", "D．")):
                print(round(l["bbox"][1],1), round(l["bbox"][0],1), repr(txt[:80]))
