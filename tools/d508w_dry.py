# -*- coding: utf-8 -*-
"""D508W dry-run：水印全集关联题目，核验在池/golden/answers/豁免/文件存在/IMG闭合，出台账"""
import os, io, sys, csv, sqlite3, re, json, collections, hashlib
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
DB=r'E:\jin\netclass\data\app.db'
WMCSV=r'E:\jin\netclass\data\export\_d508w_水印总集_20261218.csv'
wm={}
for r in list(csv.reader(open(WMCSV,encoding='utf-8-sig')))[1:]:
    wm[(r[0],r[1])]=dict(cl=r[2],wh=r[3],src=r[4],md5='')
uniq_md5={v['md5'] for v in wm.values()}
print('水印磁盘',len(wm),'唯一md5(短)',len(uniq_md5))
c=sqlite3.connect(r'file:%s?mode=ro'%DB,uri=True); c.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
EXEMPT={1203066,1202862,1048129,143400,807060}
golden={x['qid'] for x in c.execute("SELECT qid FROM golden_truth")}
ans={x['question_id'] for x in c.execute("SELECT question_id FROM answers")}
rows=[]
for q in c.execute("SELECT id,resource_id,stem,options,answer,analysis,images,pickable,qtype,seq FROM questions"):
    rid=str(q['resource_id'])
    fields={'stem':IMG.findall(q['stem'] or ''),'options':IMG.findall(q['options'] or ''),'answer':IMG.findall(q['answer'] or ''),'analysis':IMG.findall(q['analysis'] or '')}
    try: imgs=[str(x) for x in (json.loads(q['images'] or '[]') or [])]
    except Exception: imgs=[]
    wm_here=[]
    for fn in imgs+fields['stem']+fields['options']+fields['answer']+fields['analysis']:
        if (rid,fn) in wm: wm_here.append(fn)
    if not wm_here: continue
    fld=set()
    for fn in set(wm_here):
        for k,v in fields.items():
            if fn in v: fld.add(k)
    # 文件存在核验
    miss=[fn for fn in set(wm_here) if not os.path.exists(os.path.join(MEDIA,rid,fn))]
    # IMG 闭合：文本里 【IMG: 与 】 计数
    closed=all((q[f] or '').count('【IMG:')==(q[f] or '').count('】') for f in ('stem','options','answer','analysis'))
    rows.append(dict(qid=q['id'],rid=rid,fn=','.join(sorted(set(wm_here))),
        fld=','.join(sorted(fld)),pick=q['pickable'],qtype=q['qtype'],seq=q['seq'],
        golden=q['id'] in golden,ans=q['id'] in ans,exempt=q['id'] in EXEMPT,
        miss=','.join(miss),closed=closed,cl=','.join(sorted({wm[(rid,f)]['cl'] for f in set(wm_here)}))))
pool=[r for r in rows if r['pick']==1]
print('涉及题',len(rows),'在池',len(pool),'池外',len(rows)-len(pool))
print('golden题',{r['qid'] for r in rows if r['golden']},'answers题',{r['qid'] for r in rows if r['ans']},'豁免',{r['qid'] for r in rows if r['exempt']})
print('文件缺失题',{r['qid'] for r in rows if r['miss']},'IMG不闭合题',{r['qid'] for r in rows if not r['closed']})
bad=[r for r in rows if r['golden'] or r['ans'] or r['exempt'] or r['miss'] or not r['closed']]
print('需人工复核(非安全)',len(bad))
for r in bad: print('  ',r['qid'],r['rid'],r['fld'],'golden',r['golden'],'ans',r['ans'],'exempt',r['exempt'],'miss',r['miss'],'closed',r['closed'])
# 出 dry 台账
OUT=r'E:\jin\netclass\data\export\_d508w_摘除_dry_20261218.csv'
with open(OUT,'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['qid','rid','field','pickable','qtype','seq','cluster','files','golden','answers','exempt','file_missing','img_closed'])
    for r in sorted(rows,key=lambda z:(z['pick']==0,z['qid'])):
        w.writerow([r['qid'],r['rid'],r['fld'],r['pick'],r['qtype'],r['seq'],r['cl'],r['fn'],r['golden'],r['ans'],r['exempt'],r['miss'],r['closed']])
print('dry台账',OUT)
# 在池题清单
print('--- 在池题 ---')
for r in sorted(pool,key=lambda z:z['qid']):
    print(f"#{r['qid']} rid{r['rid']} {r['qtype']} seq{r['seq']} [{r['fld']}] {r['fn']} ({r['cl']})")
