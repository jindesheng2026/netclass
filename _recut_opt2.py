import sys, csv, random
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    rows=c.execute('select id,resource_id,seq,qtype,stem,answer,options from questions where resource_id in (%s) and pickable=1 and has_answer=1 and qtype=%s'%(ph,"'choice'"),RIDS).fetchall()
random.seed(7)
for i,r in enumerate(random.sample(rows,10),1):
    print('【C%d】rid=%s seq=%s'%(i,r[1],r[2]))
    print(' 题:',(r[4] or '').replace('\n',' ')[:150])
    print(' 选项:',(r[6] or '').replace('\n',' ')[:180])
    print(' 答:',(r[5] or '')[:30])
    print()
