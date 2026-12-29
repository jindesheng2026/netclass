# -*- coding: utf-8 -*-
import os, sys, csv, random
ROOT=r'E:\jin\netclass'
sys.path.insert(0,ROOT); os.chdir(ROOT)
import numpy as np
from PIL import Image
import config
# 横幅复核
for rid,fn in [('731478','p731478_003.png')]:
    p=os.path.join(config.MEDIA_DIR,rid,fn)
    with Image.open(p) as im: a=np.array(im.convert('RGB')).astype(np.int16)
    mx=a.max(2);mn=a.min(2); sat=((mx-mn)>=60).mean()
    print('横幅',fn,'size',im.size,'sat>=60=',round(float(sat),3),'meanRGB',a.reshape(-1,3).mean(0).round(1))
random.seed(3)
for bucket in ['hint_mono','nohint_mono']:
    rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D37',f'D37_bucket_{bucket}.csv'),encoding='utf-8-sig')))
    print('='*30,bucket,len(rows))
    for r in random.sample(rows,8):
        print('#%s rid%s %s %sx%s asp=%s seg=%s | %s'%(r['qid'],r['rid'],r['fn'],r['w'],r['h'],r['asp'],r['seg'],r['stem'][:48].replace('\n',' ')))
