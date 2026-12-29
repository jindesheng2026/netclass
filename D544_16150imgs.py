# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config,glob
md=os.path.join(config.DATA_DIR,'media','16150')
files=sorted(glob.glob(os.path.join(md,'*')))
print('图片文件数',len(files))
from PIL import Image
for f in files:
    try:
        im=Image.open(f); w,h=im.size
        print(os.path.basename(f),w,h,os.path.getsize(f))
    except Exception as e:
        print(os.path.basename(f),'读失败',e)
