import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\中考【数学】专项\2026中考数学一模试卷\数学（上海卷）.pdf"
d=fitz.open(p); pg=d[0]; r=pg.rect
# 题干
c1=fitz.Rect(r.x0+120, r.y0+r.height*0.385, r.x0+330, r.y0+r.height*0.405)
pg.get_pixmap(matrix=fitz.Matrix(14,14), clip=c1).save(r"E:\jin\netclass\data\export\_stem_zoom.png")
# B 选项
c2=fitz.Rect(r.x0+150, r.y0+r.height*0.415, r.x0+260, r.y0+r.height*0.45)
pg.get_pixmap(matrix=fitz.Matrix(14,14), clip=c2).save(r"E:\jin\netclass\data\export\_B_zoom.png")
print("ok")
