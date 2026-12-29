# -*- coding: utf-8 -*-
import os,sys
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
from PIL import Image
md=os.path.join(ROOT,'data','media','16150')
def grid(tag,files):
    ims=[Image.open(os.path.join(md,f)) for f in files]
    cw=max(i.width for i in ims); ch=max(i.height for i in ims); g=20
    canvas=Image.new('RGB',(cw*2+g*3,ch*2+g*3),'white')
    for k,im in enumerate(ims):
        r,c=divmod(k,2); x=g+c*(cw+g); y=g+r*(ch+g); canvas.paste(im,(x,y))
    # 缩到宽<=2800
    if canvas.width>2800:
        sc=2800/canvas.width; canvas=canvas.resize((2800,int(canvas.height*sc)))
    out=os.path.join(ROOT,'scratch/D544',tag+'.png'); canvas.save(out); print(out,canvas.size)
grid('072_opt',['p16150_037.png','p16150_038.png','p16150_039.png','p16150_040.png'])
grid('074_opt',['p16150_044.png','p16150_045.png','p16150_046.png','p16150_047.png'])
