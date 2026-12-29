import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    rows=c.execute('select id,resource_id,seq,qtype,stem,answer,txt_bad,cond_bad,cond_reason,opts_bad,has_answer,sub,is_final from questions where resource_id in (%s) and pickable=0 and (txt_bad is null or txt_bad=%s) and (cond_bad is null or cond_bad=%s) and has_answer=1'% (ph,"''","''"),RIDS).fetchall()
print('样本数',len(rows))
for r in rows[:5]:
    print('---',r[0],'rid',r[1],'seq',r[2],r[3])
    print('stem:',(r[4] or '')[:80].replace('\n','|'))
    print('ans:',(r[5] or '')[:40],'opts_bad:',r[9],'sub:',r[11],'final:',r[12])
