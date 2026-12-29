import pymupdf as fitz
doc=fitz.open(r"E:\jin\netclass\data\tmp_742217.pdf")
print("页数",len(doc))
for pno in range(len(doc)):
    t=doc[pno].get_text()
    if "长方形纸带" in t:
        print("p%d"%(pno+1), t[:400].replace("\n","⏎"))
        print("  images:",len(doc[pno].get_images()))
doc.close()
