import os, sys, re
os.chdir(r"E:\jin\netclass")
import fitz
files = [
 (1942494, r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\八上数学第一次月考试卷-25秋\【北师】8上数学第1次月考【第1-2章】.pdf", ["运算正确的是"]),
 (1963576, r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\浙教版-新版\【浙教】八下数学单元检测-新版\第3章 数据分析初步（提升卷）.pdf", ["什锦"]),
 (1949706, r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教（五四制）\【沪教54】八上数学单元检测-新版\第21章 一元二次方程（基础卷）.pdf", ["有两个不相等的实数根"]),
]
for qid, path, keys in files:
    print("=" * 20, "#%s" % qid, os.path.basename(path))
    if not os.path.exists(path):
        print("文件不存在"); continue
    d = fitz.open(path)
    print("页数", d.page_count)
    for pno in range(d.page_count):
        t = d[pno].get_text()
        if any(k in t for k in keys):
            print("---- p%d ----" % (pno + 1))
            print(t)
    d.close()
    print()
