import sys, csv, collections, json
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    rows=c.execute("select qtype,pickable,has_answer,options,stem from questions where resource_id in (%s)"%ph,RIDS).fetchall()
tot=collections.Counter(); empty=collections.Counter()
for q,pk,ha,op,st in rows:
    if pk!=1: continue
    tot[q]+=1
    o=(op or '').strip()
    ok = o not in ('','[]','null','None','{}') and len(o)>3
    if not ok: empty[q]+=1
print('68卷可抽题按题型: options 空/总')
for k in tot: print('  %-8s %4d/%4d'%(k,empty[k],tot[k]))
