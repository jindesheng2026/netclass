import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    for col in ('txt_bad','cond_bad','opts_bad'):
        rs=c.execute('select %s, count(*) from questions where resource_id in (%s) and pickable=0 group by %s order by 2 desc limit 8'%(col,ph,col),RIDS).fetchall()
        print('==',col, [(str(a)[:20],b) for a,b in rs])
