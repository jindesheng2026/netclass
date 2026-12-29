# -*- coding: utf-8 -*-
"""合并旧在池病害清单与本轮 B06/B15 新分级，出最新在池总台账（dry-run）。"""
import csv, os, collections, sqlite3
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); DB=os.path.join(ROOT,'data','app.db')
TODAY='20261216'
old=list(csv.DictReader(open(os.path.join(EXP,f'_r105_全学科在池病害清单_{TODAY}.csv'),encoding='utf-8-sig')))
b06={r['题目id']:r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_B06全库分级_{TODAY}.csv'),encoding='utf-8-sig')) if r['在池']=='是'}
b15={r['题目id']:r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_B15全库分级_{TODAY}.csv'),encoding='utf-8-sig')) if r['在池']=='是'}
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
def gsub(q):
    r=con.execute("SELECT r.grade g,r.subject s FROM questions q2 JOIN resources r ON q2.resource_id=r.id WHERE q2.id=?",(q,)).fetchone()
    return (r['g'] or '',r['s'] or '') if r else ('','')
out=[]
for r in old:
    q=r['题目id']
    if q in b06:
        n=b06[q]; bucket='B06_乱码残文'; act={'A可留池':'留池复核','B回源':'source','B符号待辨':'source','B引流转B04b':'clean','C出池候选':'drop'}[n['分级']]
        out.append([n['年级'],n['学科'],q,r['资源id'],r['seq'],r['题型'],bucket,act,n['分级'],n['题干摘要']])
    elif q in b15:
        n=b15[q]; bucket='B15_解析句级重复'
        act={'整段双遍(人工去重)':'source','多句呼应(待复核)':'source','碎片乱码(并入B06)':'source','单句呼应(模板误伤)':'误报回池'}.get(n['子类'],'source')
        out.append([n['年级'],n['学科'],q,r['资源id'],r['seq'],r['题型'],bucket,act,n['子类'],n['首重复句']])
    else:
        g,s=gsub(q)
        out.append([g,s,q,r['资源id'],r['seq'],r['题型'],r['桶码'],r['动作'],'',r['题干摘要']])
# 补 B06/B15 新捞出但旧清单没有的在池题
oldids={r['题目id'] for r in old}
for n in list(b06.values())+list(b15.values()):
    if n['题目id'] not in oldids:
        if n in b06.values():
            act={'A可留池':'留池复核','B回源':'source','B符号待辨':'source','B引流转B04b':'clean','C出池候选':'drop'}.get(n['分级'],'source')
            out.append([n['年级'],n['学科'],n['题目id'],n['资源id'],n['seq'],n['题型'],'B06_乱码残文',act,n['分级'],n['题干摘要']])
        else:
            out.append([n['年级'],n['学科'],n['题目id'],n['资源id'],n['seq'],n['题型'],'B15_解析句级重复','source',n['子类'],n['首重复句']])
con.close()
G={'七年级':0,'八年级':1,'九年级':2,'一年级':3,'二年级':4,'三年级':5,'四年级':6,'五年级':7,'六年级':8,'高一':9,'高二':10,'高三':11}
out.sort(key=lambda z:(G.get(z[0],99),z[1],z[6],z[3],z[4] or 0))
fp=os.path.join(EXP,f'_r105_在池病害总台账_新口径_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['年级','学科','题目id','资源id','seq','题型','桶码','动作','分级/子类','摘要'])
    w.writerows(out)
print('->',fp,'行',len(out))
c=collections.Counter((z[0],z[6]) for z in out)
for k,n in sorted(c.items(),key=lambda kv:(G.get(kv[0][0],99),kv[0][1])): print(' ',k,n)
