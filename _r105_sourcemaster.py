# -*- coding: utf-8 -*-
"""汇总 B06 回源 + B15 待处置，按年级顺序出跨学科回源主清单（dry-run）。"""
import csv, os, sqlite3, collections, re
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); DB=os.path.join(ROOT,'data','app.db')
TODAY='20261216'
b06=list(csv.DictReader(open(os.path.join(EXP,f'_r105_B06全库分级_{TODAY}.csv'),encoding='utf-8-sig')))
b15=list(csv.DictReader(open(os.path.join(EXP,f'_r105_B15全库分级_{TODAY}.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rm={str(r['id']):(r['path'],r['name']) for r in con.execute("SELECT id,path,name FROM resources")}
con.close()
GORDER={'七年级':0,'八年级':1,'九年级':2,'一年级':3,'二年级':4,'三年级':5,'四年级':6,'五年级':7,'六年级':8,'高一':9,'高二':10,'高三':11}
rows=[]
for r in b06:
    if r['在池']!='是': continue
    if r['分级']=='B回源':
        act='回源·对照原卷重切/补全'
    elif r['分级']=='B符号待辨':
        act='回源·新运算符号辨真(⊗/★/*)'
    elif r['分级']=='B引流转B04b':
        act='转B04b·引流剥离复核'
    elif r['分级']=='A可留池':
        continue
    else: act='出池候选'
    rows.append(dict(gbl=r['年级'],sub=r['学科'],rid=r['资源id'],qid=r['题目id'],seq=r['seq'],qt=r['题型'],
        bucket='B06',act=act,detail=f"括号{r['括号拼件']}/符号{r['乱码数']}/�{r['FFFD数']}/待辨{r['符号待辨']}",ans=r['答案'],stem=r['题干摘要']))
for r in b15:
    if r['在池']!='是': continue
    cls=r['子类']
    if cls.startswith('整段双遍'): act='人工去重·前后两遍'
    elif cls.startswith('多句呼应'): act='待复核·多句重复'
    elif cls.startswith('碎片乱码'): act='并入B06·回源'
    elif cls.startswith('单句呼应'): continue  # 误报回池
    else: continue
    rows.append(dict(gbl=r['年级'],sub=r['学科'],rid=r['资源id'],qid=r['题目id'],seq=r['seq'],qt=r['题型'],
        bucket='B15',act=act,detail=f"重复句{r['重复句数']}",ans='',stem=r['首重复句']))
def gk(g): return GORDER.get(g,99)
rows.sort(key=lambda z:(gk(z['gbl']),z['sub'],z['rid'],z['seq'] or 0))
fp=os.path.join(EXP,f'_r105_跨年级回源主清单_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['年级','学科','桶','处置动作','资源id','源卷路径','源卷名','题目id','seq','题型','明细','答案','题干/重复句'])
    for z in rows:
        path,name=rm.get(z['rid'],('',''))
        w.writerow([z['gbl'],z['sub'],z['bucket'],z['act'],z['rid'],path,name,z['qid'],z['seq'],z['qt'],z['detail'],z['ans'],z['stem']])
print('->',fp,' 题',len(rows))
c=collections.Counter((z['gbl'],z['sub'],z['bucket'],z['act']) for z in rows)
for k,n in sorted(c.items(),key=lambda kv:(gk(kv[0][0]),kv[0][1])): print(' ',k,n)
