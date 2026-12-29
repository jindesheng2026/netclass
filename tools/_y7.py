import sqlite3, re, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
pua={}
for r in csv.reader(open(r'E:\jin\netclass\data\export\PDF公式层扫描_20261205.csv',encoding='utf-8-sig')):
    if r and r[0].isdigit(): pua[int(r[0])]=float(r[6] or 0)
THEME=re.compile(r'计算器|开方|立方根|平方根|二次根式|算术平方根|≈')
rows=[]
for rid,name,ext,qc in cur.execute("select id,name,ext,question_count from resources where subject='数学'"):
    p=pua.get(rid,0)
    if not (1.0<=p<=8.0): continue
    if not THEME.search(name or ''): continue
    n=cur.execute("select count(*) from questions where resource_id=? and pickable=1",(rid,)).fetchone()[0]
    if not n: continue
    rows.append((rid,name[:44],round(p,2),qc,n))
rows.sort(key=lambda x:-x[2])
print('卷级候选',len(rows))
for r in rows[:15]: print(' ',r)
with open(r'E:\jin\netclass\data\export\根号层可疑卷_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['卷id','卷名','PUA%','题数','可挑题']); w.writerows(rows)
