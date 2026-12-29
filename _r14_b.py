import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db
from PIL import Image
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2100421")
d=r"E:\jin\netclass\data\media\739072"
print("目录存在:",os.path.isdir(d))
for n in range(146,162):
    for ext in (".wmf",".png",".emf"):
        p=os.path.join(d,"p739072_%d%s"%(n,ext))
        if os.path.exists(p):
            print(n,ext,os.path.getsize(p))
            break
    else:
        print(n,"缺失")
print("docx 存在:",os.path.exists(r["path"]))
