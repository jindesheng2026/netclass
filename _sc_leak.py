# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'(故答案为|故选\\s*[：:]|答案\\s*[：:]|【答案】|参考答案|答\\s*[：:])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,qtype,stem,answer,pickable from questions").fetchall()
tot=0; po=0; byk=collections.Counter(); ex=[]
for qid,rid,seq,qt,st,ans,pk in rows:
    s=st or ''
    m=PAT.search(s)
    if not m: continue
    tot+=1
    if pk==1: po+=1
    byk[m.group(1).strip()]+=1
    if len(ex)<10 and pk==1: ex.append((qid,rid,seq,qt,m.group(0),s[max(0,m.start()-30):m.start()+40].replace('\n','⏎'),(ans or '')[:30]))
print('全库命中',tot,'| 池内',po)
print('关键词:',dict(byk))
print('--- 池内抽样 ---')
for x in ex: print('  q%d r%d s%d %s [%s]\n     …%s…\n     ans=%s'%x)
