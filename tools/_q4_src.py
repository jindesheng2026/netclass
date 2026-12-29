import os, sys
os.chdir(r"E:\jin\netclass")
import fitz, warnings
warnings.filterwarnings("ignore")
jobs = [
 (r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\苏科版\【苏科】七下数学期末专题复习-25春\【考点训练】05 一元一次不等式.pdf", ["一元一次不等式组的个数"]),
 (r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\人教版\【人教】七下数学一课一练-25春\8.1 平方根（分层练习）.pdf", ["102.01"]),
 (r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\苏科（数学）\【苏科】七上数学专项练习-新版\第3章 代数式（6类压轴题专练）.pdf", ["观察下列单项式"]),
]
for path, keys in jobs:
    print("=" * 20, os.path.basename(path))
    d = fitz.open(path)
    print("页数", d.page_count)
    for pno in range(d.page_count):
        t = d[pno].get_text()
        if any(k in t for k in keys):
            print("---- p%d ----" % (pno + 1))
            print(t[:2200])
    d.close()
    print()
