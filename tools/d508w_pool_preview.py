# -*- coding: utf-8 -*-
"""导出在池引用唯一水印图 + 拼贴目视预览"""
import os, io, sys, csv, sqlite3, re, json, collections
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=400000000
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
WMCSV=r'E:\jin\netclass\data\export\_d508w_水印全集_20261218.csv'
wm={}
for r in list(csv.reader(open(WMCSV,encoding='utf-8-sig')))[1:]:
    wm[(r[0],r[1])]=dict(cl=r[2],wh=r[3],src=r[5])
c=sqlite3.connect(r'file:E:\jin\netclass\data\app.db?mode=ro',uri=True); c.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
refs=collections.defaultdict(list)
for q in c.execute("SELECT id,resource_id,stem,options,analysis,images,pickable FROM questions"):
    if q['pickable']!=1: continue
    rid=str(q['resource_id'])
    fields={'stem':IMG.findall(q['stem'] or ''),'options':IMG.findall(q['options'] or ''),'analysis':IMG.findall(q['analysis'] or '')}
    try: imgs=[str(x) for x in (json.loads(q['images'] or '[]') or [])]
    except Exception: imgs=[]
    for fn in imgs+fields['stem']+fields['options']+fields['analysis']:
        if (rid,fn) in wm:
            refs[(rid,fn)].append(q['id'])
print('在池唯一水印图',len(refs))
# 拼贴：每行一张，带文件名标签
items=sorted(refs.items(),key=lambda kv:(kv[0][0],kv[0][1]))
cellw,cellh=300,120; cols=2
rows=(len(items)+cols-1)//cols
sheet=Image.new('RGB',(cols*cellw,rows*(cellh+24)),'white')
dr=ImageDraw.Draw(sheet)
for i,((rid,fn),qids) in enumerate(items):
    p=os.path.join(MEDIA,rid,fn)
    x=(i%cols)*cellw; y=(i//cols)*(cellh+24)
    dr.text((x+2,y+2),f'{rid} {fn} [{wm[(rid,fn)]["cl"]}] q={qids[:2]}',fill='black')
    try:
        im=Image.open(p).convert('RGB')
        im.thumbnail((cellw-10,cellh-10))
        sheet.paste(im,(x+5,y+22))
    except Exception as e:
        dr.text((x+5,y+40),f'ERR {e}',fill='red')
OUT=r'E:\jin\netclass\data\export\_d508w_在池引用_预览.png'
sheet.save(OUT)
print('预览',OUT,'尺寸',sheet.size)
# 同时写唯一图清单
with open(r'E:\jin\netclass\data\export\_d508w_在池引用唯一图.csv','w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','cluster','wh','src','qids'])
    for (rid,fn),qids in items: w.writerow([rid,fn,wm[(rid,fn)]["cl"],wm[(rid,fn)]["wh"],wm[(rid,fn)]["src"],','.join(map(str,qids))])
