# -*- coding: utf-8 -*-
import os,sys,numpy as np
from PIL import Image
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
def col_blocks(p, gap=18):
    a=np.array(Image.open(p).convert('L')); h,w=a.shape
    dark=(a<200).sum(axis=0); cols=dark>max(1,h*0.004)
    # 找连续墨迹块，块间空白>=gap 列才算分隔
    blocks=[]; i=0; start=None
    runs=[]
    for x,v in enumerate(cols):
        if v and start is None: start=x
        if not v and start is not None: runs.append((start,x-1)); start=None
    if start is not None: runs.append((start,w-1))
    # 合并间隔<gap 的 run
    merged=[]
    for s,e in runs:
        if merged and s-merged[-1][1]-1 < gap:
            merged[-1]=(merged[-1][0],e)
        else: merged.append((s,e))
    return len(merged),merged,w
for p in [r'data\media\737644\p737644_p1_1.png']:
    n,blocks,w=col_blocks(p)
    print(p,'列块数(gap18)=',n,'宽',w)
    for b in blocks: print('  块',b,'宽',b[1]-b[0]+1)
