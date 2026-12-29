# -*- coding: utf-8 -*-
import os, csv, sys, time
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\jin\netclass\data\media"
loose=sorted(x for x in os.listdir(p) if not x.isdigit() and os.path.isfile(os.path.join(p,x)))
print("剩余散落", len(loose), flush=True)
man=r"E:\jin\netclass\data\backup\_media_loose2_%s.csv" % time.strftime("%Y%m%d_%H%M%S")
size=0; done=0
with open(man,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["文件名","字节"])
    for x in loose:
        fp=os.path.join(p,x)
        try:
            s=os.path.getsize(fp); size+=s; w.writerow([x,s]); os.remove(fp); done+=1
        except Exception as e:
            print("跳过",x,e,flush=True)
        if done%5000==0: f.flush(); print("进度",done,"%.0f MB"%(size/1048576),flush=True)
print("完成 删除 %d 个 %.1f MB" % (done,size/1048576),flush=True)
print("剩余条目", len(os.listdir(p)), flush=True)
