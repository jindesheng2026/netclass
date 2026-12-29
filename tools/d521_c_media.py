# -*- coding: utf-8 -*-
import os, sys
ROOT=r"E:\jin\netclass"
C=[22076,29774,22496,20606,21264,22485,10932]
alts=["media","media_orig","media_bak","media_ads_removed","_audit_media","_dbg_media"]
for rid in C:
    row=[]
    for d in alts:
        p=os.path.join(ROOT,"data",d,str(rid))
        n=len(os.listdir(p)) if os.path.isdir(p) else 0
        row.append("%s=%d"%(d,n))
    print("rid",rid," ".join(row))
