# -*- coding: utf-8 -*-
"""v6 改动风险校验：题干去图后过短 / 解析衰减过半 / 新文仍含引流。"""
import csv, re, os, datetime
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
TODAY=datetime.date.today().strftime('%Y%m%d')
f=os.path.join(EXP,f'_r105_P1剥离dryrun_v6_{TODAY}.csv')
IMG=re.compile(r'【IMG:[^】]*】')
TRAIL=re.compile(r'微信[:：]?\s*\d{5,}|资料联系|同步课程|升学资讯|第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页')
rows=list(csv.DictReader(open(f,encoding='utf-8-sig')))
risk=[]
for x in rows:
    old=x['旧文']; new=x['新文']
    if x['字段']=='stem':
        nn=len(re.sub(r'\s','',IMG.sub('',new)))
        if nn<6: risk.append((x['题目id'],x['桶码'],'题干过短',nn,new[:50]))
    else:
        lo=len(re.sub(r'\s','',old)); ln=len(re.sub(r'\s','',new))
        if lo>40 and ln<lo*0.5: risk.append((x['题目id'],x['桶码'],'解析衰减过半',f'{lo}->{ln}',new[:50]))
    if TRAIL.search(new): risk.append((x['题目id'],x['桶码'],'仍含引流','',new[:60]))
print('改动',len(rows),'风险',len(risk))
for r in risk: print(r)
