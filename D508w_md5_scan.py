# -*- coding: utf-8 -*-
"""D508W 曹老师数学广告族：横幅+人像二维码 md5 精扫（体积桶预筛），回查 DB 引用题。只读。"""
import os,io,sys,hashlib,time,csv,collections,sqlite3,re
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
MEDIA=os.path.join(ROOT,'data','media')
import config
CLUSTER={
 '8e985e79c7753a8ffdf80f39cf97cf1b':('band','634x197',77477),
 '02da81f67b3e9ab2e44a02892b1053b2':('qr','298x299',50408),
}
SZ2CL={77477:'band',50408:'qr'}
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<16),b''): h.update(b)
    return h.hexdigest()
t0=time.time(); npng=0; szhit=0; md5hit=[]; size_miss=collections.Counter()
for root,dirs,files in os.walk(MEDIA):
    for f in files:
        if not f.lower().endswith('.png'): continue
        p=os.path.join(root,f)
        try: s=os.path.getsize(p)
        except OSError: continue
        npng+=1
        if s not in SZ2CL: continue
        szhit+=1
        try: h=md5(p)
        except OSError: continue
        rid=os.path.basename(root)
        if h in CLUSTER:
            cl,wh,_=CLUSTER[h]
            md5hit.append((rid,f,cl,wh,s,h,p))
        else:
            size_miss[SZ2CL[s]]+=1
    if npng % 500000 < 100:
        print('进度 png=%d 体积桶=%d md5命中=%d %.0fs'%(npng,szhit,len(md5hit),time.time()-t0),flush=True)
print('=== 全库 png',npng,'体积桶',szhit,'md5命中',len(md5hit),'耗时%.0fs'%(time.time()-t0))
print('体积桶内 md5 不符:',dict(size_miss))
# 回查 DB 引用
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
refmap=collections.defaultdict(list)
for r in c.execute('SELECT id,resource_id,images FROM questions WHERE images IS NOT NULL AND images<>""'):
    for fn in re.findall(r'[^\s"\[\],]+\.png',r['images'] or ''):
        refmap[fn].append(r['id'])
byrid=collections.Counter(x[0] for x in md5hit)
print('命中卷数',len(byrid),'top',byrid.most_common(15))
clcnt=collections.Counter(x[2] for x in md5hit)
print('分簇',dict(clcnt))
OUT=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
os.makedirs(os.path.dirname(OUT),exist_ok=True)
with open(OUT,'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','cluster','size_wh','bytes','md5','qids'])
    for rid,f,cl,wh,s,h,p in sorted(md5hit):
        w.writerow([rid,f,cl,wh,s,h,';'.join(map(str,refmap.get(f,[])))])
print('清单',OUT)
# 打印被题引用的命中
used=[x for x in md5hit if refmap.get(x[1])]
print('=== 被题库引用的命中',len(used),'===')
for rid,f,cl,wh,s,h,p in sorted(used):
    print(cl,rid,f,'qids=',refmap.get(f))
c.close()
