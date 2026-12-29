import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
rd=csv.reader(open(r'E:\jin\netclass\data\export\题型误判修复_明细_20261205.csv',encoding='utf-8-sig'))
next(rd); ids=[int(r[0]) for r in rd if r]
ph=','.join('?'*len(ids))
print('总数/可挑/opts_bad', cur.execute('select count(*),sum(pickable),sum(opts_bad) from questions where id in (%s)'%ph,ids).fetchone())
for b in cur.execute('select cond_reason,count(*) from questions where id in (%s) and pickable=0 group by 1'%ph,ids): print(' ',b)
for r in cur.execute('select id,options from questions where id in (%s) and pickable=0 limit 6'%ph,ids): print(' 样例',r[0],(r[1] or '')[:90])
