# -*- coding: utf-8 -*-
import sys, re, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]*)】')
HAN=re.compile(r'[\u4e00-\u9fff]')
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis,qtype from questions where pickable=1").fetchall()
allok=0; part=[]; none_=[]
for qid,rid,seq,st,al,qt in rows:
    s=st or ''
    fns=IMG.findall(s)
    if len(fns)<3 or len(HAN.findall(s))>20: continue
    d=os.path.join(MED,str(rid))
    miss=[f for f in fns if not os.path.exists(os.path.join(d,f))]
    if not miss: allok+=1
    elif len(miss)==len(fns): none_.append((qid,rid,seq,len(fns),miss[:2],qt))
    else: part.append((qid,rid,seq,len(fns),len(miss),miss[:2],qt))
print('题干全图共',allok+len(part)+len(none_))
print('  图全在（只是图多）',allok)
print('  部分图缺失',len(part))
print('  图全缺',len(none_))
print('--- 部分缺失 抽样12 ---')
for x in part[:12]: print('  q%d rid%d s%d 图%d 缺%d %s %s'%(x[0],x[1],x[2],x[3],x[4],x[5],x[6]))
print('--- 全缺 抽样12 ---')
for x in none_[:12]: print('  q%d rid%d s%d 图%d %s %s'%(x[0],x[1],x[2],x[3],x[4],x[5]))
