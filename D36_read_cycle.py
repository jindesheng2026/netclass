# -*- coding: utf-8 -*-
import os,re,sys
OUT=r'E:\jin\netclass\scratch\D36\docconv'
jobs=[
 (1571168,'【精品】小升初数学高频考点过关演练-数的认识（解析版）.txt'),
 (1571427,'2017小升初数学高频考点过关演练1-数的认识（解析版）.txt'),
 (1571468,'小升初数学高频考点过关演练-数的认识（解析版）.txt'),
]
for qid,fn in jobs:
    t=open(os.path.join(OUT,fn),'rb').read().decode('utf-8',errors='replace')
    print('#'*72); print('qid',qid)
    for kw in ['循环的圆点','尽可能的小','尽可能小']:
        for m in re.finditer(kw,t):
            s=max(0,m.start()-80); e=min(len(t),m.end()+300)
            print('---',kw,'---'); print(t[s:e].replace('\r','')); break
        break
