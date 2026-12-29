import os, sys, re
os.chdir(r"E:\jin\netclass")
import fitz, warnings
warnings.filterwarnings("ignore")
p = r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\苏科版\【苏科】七下数学期末专题复习-25春\【考点训练】05 一元一次不等式.pdf"
d = fitz.open(p)
print("页数", d.page_count)
for pno in range(d.page_count):
    t = d[pno].get_text()
    if "不等式组的个数" in t or ("①" in t and "②" in t and "③" in t):
        print("---- p%d ----" % (pno + 1))
        print(t[:1600])
        print("=====")
d.close()
