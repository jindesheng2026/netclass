import sys, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    sub=c.execute('select subject,count(*) from resources where id in (%s) group by subject'%ph,RIDS).fetchall()
    print('subject:',[(a,b) for a,b in sub])
    rows=c.execute('select qtype,length(stem) L,has_answer,pickable from questions where resource_id in (%s)'%ph,RIDS).fetchall()
b=collections.Counter(); why=collections.Counter()
for q,l,ha,pk in rows:
    if pk: continue
    if not ha: continue
    if l<8: why['stem<8']+=1
    elif q not in ('solve','proof','解答','计算') and q!='fill' and q not in ('judge','multi') and l>320: why['数学题>320字']+=1
    elif l>150: why['长题>150字']+=1
    else: why['其他规则']+=1
    b['%s/%d-%d'%(q,l//50*50,l//50*50+49)]+=1
print('无标记出池 but 有答案:', sum(why.values()))
for k,v in why.most_common(): print('  %5d %s'%(v,k))
