# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0,r"E:\jin\netclass")
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\华师大版-新版\【华师】七下数学一课一练\第8章 一元一次不等式\《解一元一次不等式》综合练习.doc"
print("exists:",os.path.exists(src),"size:",os.path.getsize(src))
try:
    import win32com.client as w
    print("win32com: yes")
except Exception as e:
    print("win32com: no", e)
# 列同目录有无 docx / 解析版
d=os.path.dirname(src)
for f in os.listdir(d):
    if "不等式" in f or "综合" in f: print("  ",f)
