import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\中考【数学】专项\2026中考数学一模试卷\数学（上海卷）.pdf"
d=fitz.open(p); pg=d[0]
# 取 B 选项附近的字符与横线
clip=fitz.Rect(150, 330, 300, 400)
words=pg.get_text("dict", clip=clip)
for b in words["blocks"]:
    for l in b.get("lines",[]):
        for s in l["spans"]:
            if s["text"].strip():
                print("SPAN", [round(v,1) for v in s["bbox"]], repr(s["text"]), s["font"])
print("---- 横线 ----")
for dr in pg.get_drawings():
    r=dr["rect"]
    if r.y0>330 and r.y1<400 and r.width>5 and r.height<3:
        print("LINE", [round(v,1) for v in (r.x0,r.y0,r.x1,r.y1)], "w=",round(r.width,1))
