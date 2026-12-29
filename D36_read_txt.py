# -*- coding: utf-8 -*-
import io,sys
p=r'E:\jin\netclass\scratch\D36\docconv\【精品】小升初数学全真模拟卷7（解析版）.txt'
raw=open(p,'rb').read()
for enc in ('utf-8','gbk','utf-16'):
    try:
        t=raw.decode(enc); print('ENC',enc,'OK len',len(t)); break
    except Exception as e: print(enc,'fail')
import re
for kw in ['出油率','0.51','17%']:
    for m in re.finditer(kw,t):
        s=max(0,m.start()-120); e=min(len(t),m.end()+180)
        print('---',kw,'---'); print(t[s:e].replace('\r','')); break
