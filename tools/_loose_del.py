# -*- coding: utf-8 -*-
import os, csv, sys, time
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\jin\netclass\data\media"
loose=sorted(x for x in os.listdir(p) if not x.isdigit() and os.path.isfile(os.path.join(p,x)))
man=r"E:\jin\netclass\data\backup\_media_loose_%s.csv" % time.strftime("%Y%m%d_%H%M%S")
size=0; done=0
with open(man,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["文件名","字节"])
    for x in loose:
        fp=os.path.join(p,x)
        try:
            s=os.path.getsize(fp); size+=s
            w.writerow([x,s]); os.remove(fp); done+=1
        except Exception as e:
            print("跳过", x, e)
print("已删散落文件 %d 个 %.1f MB  清单 %s" % (done, size/1048576, man))
print("剩余目录数", len(os.listdir(p)))
