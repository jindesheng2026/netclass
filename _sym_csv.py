# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    u=c.execute("""select count(*) from (
        select id from _sym2_bak union select id from _sym3_bak)""").fetchone()[0]
    print('两波合计影响题数',u)
    rows=[]
    for tbl,tag in (('_sym2_bak','A: Ð→∠ / ¢→′'),('_sym3_bak','B: V→△ / ^∘→° / ^′→′')):
        for qid, in c.execute("select id from "+tbl):
            rows.append((qid,tag))
    rows.append((1753870,'单题: 题干尾部答案 √(7) 摘除'))
    rows.append((1925128,'单题: 符号重建 + 分式拼回 + 删节标题'))
d={}
for q,t in rows: d.setdefault(q,[]).append(t)
p=r'E:\jin\netclass\data\export\符号乱码批量修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','处置'])
    for q,tags in sorted(d.items()): w.writerow([q,' + '.join(tags)])
print('台账',len(d),'条 ->',p)
