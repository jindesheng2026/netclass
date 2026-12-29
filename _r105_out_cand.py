# -*- coding: utf-8 -*-
import csv, os, re, sqlite3, json, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
BAD=set('ìíîïÄÅ£³�')
def opts_of(opt):
    try: return json.loads(opt or '[]')
    except: return []
cand=[]; stat=collections.Counter()
for r in rows:
    d=con.execute("SELECT stem,answer,options,pickable,has_answer FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    if not d: continue
    st,an=d['stem'] or '',d['answer'] or ''
    sb=sum(c in BAD for c in st)
    reason=None
    if r['桶']=='B13': reason='B13题段错位串题讲义'
    elif r['桶']=='B20': reason='B20悬空结尾答案碎片'
    elif r['桶']=='B06' and sb>=3: reason='B06大括号/分式坏码结构残缺'
    elif r['桶']=='B08':
        opts=opts_of(d['options']); uniq=len(set(o.strip() for o in opts))
        if len(opts)<3 or uniq<=2: reason='B08选项塌陷碎片重复'
    if reason:
        cand.append({'qid':r['题目id'],'rid':r['资源id'],'grade':r['年级'],'bucket':r['桶'],'reason':reason,
            'ans':an[:30],'stem':st[:50]})
        stat[reason]+=1
print('首批候选',len(cand))
print(dict(stat))
# 抽验：每类抽 2
import random
for reason in stat:
    sub=[c for c in cand if c['reason']==reason][:2]
    print('\n##',reason)
    for c in sub: print(' ',c['qid'],c['ans'],'|',c['stem'])
con.close()
