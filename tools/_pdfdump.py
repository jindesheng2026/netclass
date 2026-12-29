import fitz, os
p=r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\中考【数学】专项\2026中考数学一模试卷\数学（上海卷）.pdf"
print("exists", os.path.exists(p))
d=fitz.open(p)
print("pages", d.page_count)
t=d[0].get_text()
print("---- page1 raw ----")
print(t[:1200])
