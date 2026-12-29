# -*- coding: utf-8 -*-
"""复核 B15：逐题提取单题内 ≥16 字重复句，区分真双遍 / 模板误伤。"""
import csv, os, sqlite3, re, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B15子类拆分_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(ROOT+r'\data\app.db'); con.row_factory=sqlite3.Row
TAG=re.compile(r'^【(点评|分析|详解|答案|点睛|考点|解答|知识点)】')
def dup_sents(ana):
    t=ana or ''
    if len(t)<40: return []
    parts=re.split(r'([。；;！？!?\n．.])',t)
    seen={}; dups=[]
    for k in range(0,len(parts)-1,2):
        s=parts[k].strip()
        if len(s)>=16 and not TAG.match(s):
            if s in seen: dups.append(s)
            else: seen[s]=1
    return dups
by=collections.defaultdict(list)
for r in rows:
    q=r['题目id']; rr=con.execute("SELECT analysis FROM questions WHERE id=?",(q,)).fetchone()
    if not rr: continue
    dups=dup_sents(rr['analysis'])
    by[r['子类']].append((q,len(dups),dups[:1]))
con.close()
for sub,items in by.items():
    real=[x for x in items if x[1]>0]
    print(f'\n=== {sub} 共{len(items)} 重检仍命中重复 {len(real)} ===')
    for q,n,d in real[:4]:
        print(f'  #{q} 重复{n}句 | {d[0][:60]}')
