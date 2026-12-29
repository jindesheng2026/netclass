# -*- coding: utf-8 -*-
import csv, os, sqlite3, re, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B15子类拆分_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(ROOT+r'\data\app.db'); con.row_factory=sqlite3.Row
TAG=re.compile(r'^【(点评|分析|详解|答案|点睛|考点|解答|知识点)】')
def dup_sents(ana):
    t=ana or ''
    if len(t)<40: return 0
    parts=re.split(r'([。；;！？!?\n．.])',t); seen=set(); n=0
    for k in range(0,len(parts)-1,2):
        s=parts[k].strip()
        if len(s)>=16 and not TAG.match(s):
            if s in seen: n+=1
            else: seen.add(s)
    return n
dist=collections.defaultdict(list)
for r in rows:
    rr=con.execute("SELECT analysis FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    if rr: dist[r['子类']].append(dup_sents(rr['analysis']))
con.close()
for sub,ns in dist.items():
    c=collections.Counter(ns)
    ge2=sum(1 for n in ns if n>=2)
    print(f'{sub:8s} 共{len(ns):3d} 重复句分布{dict(sorted(c.items()))}  >=2句: {ge2}')
