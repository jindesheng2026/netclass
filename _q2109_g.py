import pymupdf as fitz
P1 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\2022-2023学年深圳市南山区7下期末数学试卷及答案.pdf"
doc = fitz.open(P1)
pg = doc[5]
print("page height", pg.rect.height)
for k in ("图1", "图2", "图3"):
    print(k, [ (round(r.x0,1), round(r.y0,1)) for r in pg.search_for(k) ])
# 也看图片块
for b in pg.get_text("dict")["blocks"]:
    if b["type"] == 1:
        print("IMG block", [round(v,1) for v in b["bbox"]])
doc.close()
