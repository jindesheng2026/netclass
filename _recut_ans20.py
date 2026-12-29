import sys, csv, random
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    rows=c.execute('select id,resource_id,seq,qtype,stem,answer,analysis from questions where resource_id in (%s) and pickable=1 and has_answer=1'%ph,RIDS).fetchall()
random.seed(20261213)
pick=random.sample(rows,20)
out=[]
for i,r in enumerate(pick,1):
    print('【%02d】qid=%s rid=%s seq=%s %s'%(i,r[0],r[1],r[2],r[3]))
    print('题干:',(r[4] or '').replace('\n',' ⏎ ')[:300])
    print('答案:',(r[5] or '').replace('\n',' ⏎ ')[:160])
    print('解析:',(r[6] or '').replace('\n',' ⏎ ')[:100])
    print()
