import os, sys, re
os.chdir(r"E:\jin\netclass")
from docx import Document
p = r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\精品解析：广东省深圳市福田实验教育集团侨香学校2024-2025学年八年级上学期开学数学试题（解析版）.docx"
d = Document(p)
paras = [x.text for x in d.paragraphs]
# 定位含「在数轴上的位置」的段
idx = [i for i, t in enumerate(paras) if "在数轴上的位置" in t]
print("命中段:", idx)
for i in idx:
    print("---- 段 %d 起 ----" % i)
    for j in range(max(0, i - 2), min(len(paras), i + 26)):
        t = paras[j].strip()
        if t:
            print("%4d| %s" % (j, t))
    print()
