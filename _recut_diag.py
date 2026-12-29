import sys, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    rows=c.execute('select resource_id,pickable,txt_bad,cond_bad,has_answer,images,opts_bad from questions where resource_id in (%s)'%ph,RIDS).fetchall()
print('68卷新库题数',len(rows),'可抽',sum(1 for r in rows if r[1]))
cnt=collections.Counter()
for r in rows:
    if r[1]: continue
    k=[]
    if r[2]: k.append('txt:'+str(r[2])[:14])
    if r[3]: k.append('cond:'+str(r[3])[:14])
    if r[4]==0: k.append('noans')
    cnt[' | '.join(k) or 'other']+=1
for k,v in cnt.most_common(18): print('%6d  %s'%(v,k))
