# -*- coding: utf-8 -*-
import os,sys,zipfile,re
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\人教版\【人教】九下数学一课一练\26.2 实际问题与反比例函数 同步练习.docx'
z=zipfile.ZipFile(p)
media=[n for n in z.namelist() if n.startswith('word/media/')]
print('内嵌图总数',len(media))
# 读 document.xml 找本题段(杠杆 动力臂)附近 drawing 顺序
xml=z.read('word/document.xml').decode('utf-8',errors='ignore')
print('blip/drawing 计数', xml.count('<a:blip'), xml.count('<w:drawing'))
