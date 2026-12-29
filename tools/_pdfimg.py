import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\中考【数学】专项\2026中考数学一模试卷\数学（上海卷）.pdf"
d=fitz.open(p); pg=d[0]
r=pg.rect; print(r)
clip=fitz.Rect(r.x0, r.y0+r.height*0.18, r.x1, r.y0+r.height*0.46)
pix=pg.get_pixmap(matrix=fitz.Matrix(4,4), clip=clip)
pix.save(r"E:\jin\netclass\data\export\_pdf737012_p1q1.png")
print("saved", pix.width, pix.height)
