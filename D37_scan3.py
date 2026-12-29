# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, csv, time, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
guards={}
for t,col in (('golden_truth','qid'),('manual_block','qid'),('answers','question_id')):
    try: guards[t]=set(r[0] for r in con.execute('select %s from %s'%(col,t)))
    except Exception: guards[t]=set()
def guard(q): return q in guards['golden_truth'] or q in guards['manual_block'] or q in guards['answers']
hints=('如图','图1','图2','图3','图中','阴影','示意','坐标系','平面直角','抛物线','统计图','扇形','频数分布','电路','光路','数轴','刻度','装置','天平','量筒','小车','斜面','滑轮','透镜','光线','折射','反射','框图','时间轴','体温计','压强计','测力计','木块','物块')
likes=' OR '.join(['stem LIKE ?' for _ in hints]); args=['%'+h+'%' for h in hints]
rows=con.execute("select id,resource_id,stem,images from questions where pickable=1 and images<>'[]' and (%s)"%likes,args).fetchall()
print('文本粗筛',len(rows))

def head_size(fp):
    try:
        with open(fp,'rb') as f: b=f.read(32)
        if b[:8]==b'\x89PNG\r\n\x1a\n':
            w,h=struct.unpack('>II',b[16:24]); return w,h
        if b[:2]==b'\xff\xd8':
            f.seek(2)
            while True:
                x=f.read(2)
                if len(x)<2: break
                if x[0]!=0xFF: continue
                m=x[1]
                if m in (0xC0,0xC1,0xC2,0xC3):
                    f.read(3); h,w=struct.unpack('>HH',f.read(4)); return w,h
                ln=struct.unpack('>H',f.read(2))[0]; f.seek(ln-2,1)
    except Exception: return 0,0
    return 0,0

t0=time.time(); hit=[]; n=0
for r in rows:
    q=r['id']
    if guard(q): continue
    try: imgs=json.loads(r['images'] or '[]')
    except: continue
    rid=r['resource_id']; rd=os.path.join(config.MEDIA_DIR,str(rid))
    for fn in imgs:
        fp=os.path.join(rd,fn)
        if not os.path.exists(fp): continue
        w,h=head_size(fp)
        if not h: continue
        n+=1
        asp=w/float(h)
        if (h<=120 or asp>=3.0) and asp>=2.5 and w>=150:
            hit.append((q,rid,fn,w,h,round(asp,2),(r['stem'] or '')[:40]))
con.close()
print('开图',n,'宽扁候选(asp>=2.5,w>=150)',len(hit),'耗时%.1fs'%(time.time()-t0))
os.makedirs(r'E:\jin\netclass\scratch\D37',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D37\D37_wide_cand.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','fn','w','h','asp','stem']); w.writerows(hit)
from collections import Counter
print('卷',len(set(x[1] for x in hit)),Counter(x[1] for x in hit).most_common(8))
for x in hit[:15]: print(x)
