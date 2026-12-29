# -*- coding: utf-8 -*-
"""合并 md5 命中 + 9卷 NCC 变体，落盘完整水印集并关联 DB"""
import os, io, sys, csv, hashlib, sqlite3, re, json, collections
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=400000000
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
DB=r'E:\jin\netclass\data\app.db'
SCAN_RIDS=['18331','18344','18347','18349','18880','19806','19807','19808','19809']
TPL={
 'band_g':r'E:\jin\netclass\data\media\18331\g18331_p2_7.png',
 'band_p':r'E:\jin\netclass\data\media\18331\p18331_p10_1.png',
 'qr_g':r'E:\jin\netclass\data\media\18331\g18331_p10_42.png',
 'qr_p':r'E:\jin\netclass\data\media\18331\p18331_p10_2.png',
}
CLUSTER_MD5={'cd38dda4f485ad16591c8827074dd418','8f2cc2c36d9f5998ffd6c4e28b305da0',
 'b6697d4792558b137f93ef6805b0c51b','3a1f52730f78b6f8bb2ae4231db8f783'}
def load(p,size):
    g=Image.open(p).convert('L').resize(size,Image.BILINEAR)
    x=np.array(g,float).ravel(); x-=x.mean(); return x
tpl={k:load(p,(32,8) if k.startswith('band') else (32,32)) for k,p in TPL.items()}
def ncc(x,y):
    den=np.sqrt((x*x).sum()*(y*y).sum()); return float((x*y).sum()/den) if den else 0.0
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<16),b''): h.update(b)
    return h.hexdigest()
wm={}  # (rid,fn) -> dict(cluster,wh,md5,src)
for rid in SCAN_RIDS:
    d=os.path.join(MEDIA,rid)
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith('.png'): continue
        p=os.path.join(d,f)
        try:
            with Image.open(p) as im: w,h=im.size
        except Exception: continue
        ar=w/h if h else 0
        is_band=3.6<=ar<=5.6 and h<=200 and w>=150
        is_qr=0.8<=ar<=1.25 and 100<=w<=300 and 100<=h<=300
        if not (is_band or is_qr): continue
        hh=md5(p)
        if hh in CLUSTER_MD5:
            wm[(rid,f)]=dict(cluster='md5',wh=f'{w}x{h}',md5=hh[:12],src='md5'); continue
        grp=['band_g','band_p'] if is_band else ['qr_g','qr_p']
        sz=(32,8) if is_band else (32,32)
        x=load(p,sz)
        best=max(((ncc(x,tpl[k]),k) for k in grp),key=lambda z:z[0])
        if best[0]>=0.80:
            wm[(rid,f)]=dict(cluster=best[1],wh=f'{w}x{h}',md5=hh[:12],src='ncc%.2f'%best[0])
print('完整水印磁盘集',len(wm))
# 落盘 CSV
OUT=r'E:\jin\netclass\data\export\_d508w_水印全集_20261218.csv'
with open(OUT,'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','cluster','wh','md5','src'])
    for (rid,f),v in sorted(wm.items()): w.writerow([rid,f,v['cluster'],v['wh'],v['md5'],v['src']])
print('清单',OUT)
# 关联 DB
c=sqlite3.connect(r'file:%s?mode=ro'%DB,uri=True); c.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
EXEMPT={1203066,1202862,1048129,143400,807060}
golden={x['qid'] for x in c.execute("SELECT qid FROM golden_truth")}
ans={x['question_id'] for x in c.execute("SELECT question_id FROM answers")}
refs=[]
for q in c.execute("SELECT id,resource_id,stem,options,analysis,images,pickable,qtype,seq FROM questions"):
    rid=str(q['resource_id'])
    fields={'stem':IMG.findall(q['stem'] or ''),'options':IMG.findall(q['options'] or ''),'analysis':IMG.findall(q['analysis'] or '')}
    try: imgs=[str(x) for x in (json.loads(q['images'] or '[]') or [])]
    except Exception: imgs=[]
    for fn in imgs+fields['stem']+fields['options']+fields['analysis']:
        if (rid,fn) in wm:
            fld=[k for k,v in fields.items() if fn in v]
            refs.append((q['id'],rid,fn,wm[(rid,fn)]['cluster'],','.join(fld) or 'images',q['pickable'],q['id'] in golden,q['id'] in ans,q['qtype'],q['seq']))
pool=[x for x in refs if x[5]==1]
print('被题引用 题×图',len(refs),'涉及题',len({x[0] for x in refs}))
print('在池引用',len(pool),'题',len({x[0] for x in pool}))
print('golden',len({x[0] for x in refs if x[6]}),'answers',len({x[0] for x in refs if x[7]}),'豁免',len({x[0] for x in refs if x[0] in EXEMPT}))
used={(x[1],x[2]) for x in refs}
print('磁盘水印',len(wm),'被引用',len(used),'散图',len(wm)-len(used))
print('--- 在池引用明细 ---')
for x in sorted(pool,key=lambda z:z[0]):
    print(f"#{x[0]} rid{x[1]} {x[8]} seq{x[9]} [{x[4]}] {x[2]} ({x[3]})")
# 池外引用（仍挂水印但题已出池）
out=[x for x in refs if x[5]!=1]
print('--- 池外题引用',len(out),'题',len({x[0] for x in out}),'---')
