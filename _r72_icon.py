# -*- coding: utf-8 -*-
import hashlib, os, sys, sqlite3, json, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
def md5(p):
    return hashlib.md5(open(p,'rb').read()).hexdigest()
a=r"data\media\25037\p25037_101.png"
b=r"data\media\25045\p25045_028.png"
print("101",os.path.getsize(a),md5(a))
print("028",os.path.getsize(b),md5(b))
# 扫描全库 images 列表里、体量小且 stem 独立成行的装饰图标候选：先按文件哈希反查媒体目录
target={md5(a),md5(b)}
hit=[]
for root,_,files in os.walk(r"data\media"):
    for fn in files:
        if fn.lower().endswith(".png"):
            p=os.path.join(root,fn)
            try:
                if os.path.getsize(p)<6000 and md5(p) in target:
                    hit.append(p)
            except Exception: pass
print("同款装饰图标文件数:",len(hit))
for h in hit[:10]: print(" ",h)
