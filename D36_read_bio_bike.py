# -*- coding: utf-8 -*-
import os,re,sys
OUT=r'E:\jin\netclass\scratch\D36\docconv'
jobs=[
 (144464,'专题08 健康的生活（第01期）-2015年中考生物试题分项版解析汇编（解析版）.txt',['免疫系统','病原体','抗体','免疫类型']),
 (152938,'【精品】小升初数学重点题型训练7-应用题（一）（解析版）.txt',['博物馆','游乐园','省多长时间','骑车']),
]
for qid,fn,kws in jobs:
    raw=open(os.path.join(OUT,fn),'rb').read()
    t=raw.decode('utf-8',errors='replace')
    print('#'*72); print('qid',qid)
    for kw in kws:
        idxs=[m.start() for m in re.finditer(kw,t)]
        if not idxs: continue
        for ix in idxs[:2]:
            s=max(0,ix-60); e=min(len(t),ix+260)
            print('---',kw,'---'); print(t[s:e].replace('\r',''))
        break
