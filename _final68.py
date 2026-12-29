import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    t=c.execute('select count(*),sum(pickable),sum(has_answer) from questions').fetchone()
    r=c.execute('select count(*) from resources').fetchone()[0]
    b=c.execute('select count(*) from _recut_bak').fetchone()[0]
    q68=c.execute('select count(*),sum(pickable),sum(has_answer) from questions where resource_id in (%s)'%ph,RIDS).fetchone()
    bad=c.execute("select count(*) from questions where resource_id in (%s) and (txt_bad is not null and txt_bad not in (0,'0',''))"%(ph),RIDS).fetchone()[0]
print('全库: resources=%d 题=%d 池内=%d 有答案=%d'%(r,t[0],t[1],t[2]))
print('68卷: 题=%d 可抽=%d 有答案=%d | 带txt_bad=%d'%(q68[0],q68[1],q68[2],bad))
print('_recut_bak=%d 行（仅65卷可回滚）'%b)
