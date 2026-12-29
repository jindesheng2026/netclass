# -*- coding: utf-8 -*-
"""D37 候选分桶: 几何提示词命中 / 彩底横幅 / 其余(公式条嫌疑)。只统计出桶, 不改代码。"""
import os, sys, csv, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import numpy as np
from PIL import Image
import config
FIG=('如图','图1','图2','图3','图中','阴影','示意','坐标系','平面直角','抛物线','统计图','扇形','频数分布',
     '电路','光路','数轴','刻度','装置','天平','量筒','小车','斜面','滑轮','透镜','光线','折射','反射',
     '框图','时间轴','体温计','压强计','测力计','木块','物块')
def hint(t): return any(k in t for k in FIG)
def color_ratio(rid,fn):
    p=os.path.join(config.MEDIA_DIR,str(rid),fn)
    try:
        with Image.open(p) as im: a=np.array(im.convert('RGB')).astype(np.int16)
        mx=a.max(2); mn=a.min(2); return float(((mx-mn)>=60).mean())
    except Exception: return -1.0
rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D37','D37_eq_lowem.csv'),encoding='utf-8-sig')))
buckets={'hint_color':[],'hint_mono':[],'nohint_color':[],'nohint_mono':[],'miss':[]}
for r in rows:
    rid=r['rid']; fn=r['fn']; stem=r['stem'] or ''
    if not os.path.exists(os.path.join(config.MEDIA_DIR,str(rid),fn)):
        buckets['miss'].append(r); continue
    cr=color_ratio(rid,fn)
    h=hint(stem)
    key=('hint_' if h else 'nohint_')+('color' if cr>=0.05 else 'mono')
    r['color']=round(cr,3); buckets[key].append(r)
for k,v in buckets.items(): print(k,len(v))
# 落桶明细
for k,v in buckets.items():
    with open(os.path.join(ROOT,'scratch','D37',f'D37_bucket_{k}.csv'),'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','fn','w','h','asp','seg','rk','color','stem'])
        for r in v: w.writerow([r['qid'],r['rid'],r['fn'],r['w'],r['h'],r['asp'],r['seg'],r['rk'],r.get('color',''),r['stem'][:60]])
print('明细已落 scratch/D37/D37_bucket_*.csv')
