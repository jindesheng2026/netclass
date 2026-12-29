import os, sys
os.chdir(r"E:\jin\netclass")
import fitz, warnings
warnings.filterwarnings("ignore")
p = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\浙教版-新版\【浙教】八下数学一课一练-新版\2.2 解一元二次方程（分层练习）.pdf"
d = fitz.open(p)
print("页数", d.page_count)
for pno in range(d.page_count):
    t = d[pno].get_text()
    if "嘉嘉" in t:
        print("---- p%d ----" % (pno + 1))
        print(t)
d.close()
