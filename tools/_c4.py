import sqlite3, csv, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
ff={}; pua={}
for r in csv.reader(open(r'E:\jin\netclass\data\export\PDF公式层扫描_20261205.csv',encoding='utf-8-sig')):
    if r and r[0].isdigit(): ff[int(r[0])]=float(r[7] or 0); pua[int(r[0])]=float(r[6] or 0)
hi=sorted([rid for rid,v in ff.items() if v>5.0], key=lambda r:-ff[r])
for rid in hi[:4]:
    print('==',rid,'FFFD%.1f PUA%.1f'%(ff[rid],pua[rid]),cur.execute('select name from resources where id=?',(rid,)).fetchone()[0][:40])
    for r in cur.execute('select id,stem from questions where resource_id=? and pickable=1 limit 2',(rid,)):
        print('   ',r[0],'|',re.sub(r'\s+',' ',(r[1] or ''))[:78])
