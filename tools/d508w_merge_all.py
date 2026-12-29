# -*- coding: utf-8 -*-
"""合并 9卷全集 + DB侧 NCC新增，落盘总水印集；新增卷抽看拼贴"""
import csv, io, sys, os, collections
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=400000000
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
P1=r'E:\jin\netclass\data\export\_d508w_水印全集_20261218.csv'
P2=r'E:\jin\netclass\data\export\_d508w_DB引用_NCC新增.csv'
wm={}
for r in list(csv.reader(open(P1,encoding='utf-8-sig')))[1:]:
    wm[(r[0],r[1])]=dict(cl=r[2],wh=r[3],src='md5/ncc9')
new=[]
for r in list(csv.reader(open(P2,encoding='utf-8-sig')))[1:]:
    rid,fn,wh,cl,ncc=r
    if (rid,fn) not in wm:
        wm[(rid,fn)]=dict(cl=cl,wh=wh,src='db_ncc')
    new.append((rid,fn,wh,cl,ncc))
print('合并全集',len(wm),'新增',len(new))
rids=sorted({k[0] for k in wm},key=lambda x:(len(x),x))
print('水印卷数',len(rids))
by=collections.Counter(k[0] for k in wm)
print('各卷数量',dict(sorted(by.items(),key=lambda kv:-kv[1])))
# 落盘总集
with open(r'E:\jin\netclass\data\export\_d508w_水印总集_20261218.csv','w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','cluster','wh','src'])
    for (rid,fn),v in sorted(wm.items()): w.writerow([rid,fn,v['cl'],v['wh'],v['src']])
# 新增卷抽样拼贴：每卷取前 2 张
sample=[]
seen=collections.defaultdict(int)
for rid,fn,wh,cl,ncc in sorted(new):
    if seen[rid]<2: sample.append((rid,fn,cl)); seen[rid]+=1
cellw,cellh=300,120; cols=2
rows=(len(sample)+cols-1)//cols
sheet=Image.new('RGB',(cols*cellw,rows*(cellh+24)),'white')
dr=ImageDraw.Draw(sheet)
for i,(rid,fn,cl) in enumerate(sample):
    p=os.path.join(MEDIA,rid,fn); x=(i%cols)*cellw; y=(i//cols)*(cellh+24)
    dr.text((x+2,y+2),f'{rid} {fn} [{cl}]',fill='black')
    try:
        im=Image.open(p).convert('RGB'); im.thumbnail((cellw-10,cellh-10)); sheet.paste(im,(x+5,y+22))
    except Exception as e: dr.text((x+5,y+40),f'ERR {e}',fill='red')
sheet.save(r'E:\jin\netclass\data\export\_d508w_新增卷_抽检.png')
print('抽检拼贴',len(sample),'张',sheet.size)
