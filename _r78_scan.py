# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

def norm(s):
    s=re.sub(r"\s+","",s or "")
    s=re.sub(r"【IMG:[^】]*】","",s)
    return s
groups=collections.defaultdict(list)
for r in c.execute("SELECT id,resource_id rid,seq,qtype,stem,answer,pickable,has_answer,txt_bad FROM questions"):
    k=(r['rid'],norm(r['stem']))
    if len(k[1])>=10: groups[k].append(r)
dups=[]
for (rid,key),lst in groups.items():
    if len(lst)<2: continue
    pk=any(int(x['pickable'] or 0)==1 for x in lst)
    nopk=any(int(x['pickable'] or 0)==0 for x in lst)
    mixed = pk and nopk  # 同题池内外双份
    for r in lst:
        dups.append({"题id":r['id'],"卷id":rid,"题号":r['seq'],"题型":r['qtype'],
          "pickable":int(r['pickable'] or 0),"has_answer":int(r['has_answer'] or 0),
          "池内外双份":"是" if mixed else "否",
          "txt_bad":str(r['txt_bad'] or "")[:16],"题干":(r['stem'] or '')[:30].replace("\n"," "),
          "答案":(r['answer'] or '')[:24],"同组题数":len(lst)})
print("完全重复题",len(dups),"组数",sum(1 for v in groups.values() if len(v)>=2),
      "池内外双份组",sum(1 for v in groups.values() if len(v)>=2 and any(int(x['pickable'] or 0)==1 for x in v) and any(int(x['pickable'] or 0)==0 for x in v)))
with open(r"data\export\同卷重复题副本候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(dups[0].keys())); w.writeheader(); w.writerows(dups)
c.close()
