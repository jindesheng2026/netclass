import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    rows=c.execute('select b.rid,b.qid,q.seq,q.pickable,b.stem,q.stem from _ansmix_bak b join questions q on q.id=b.qid').fetchall()
p=r'E:\jin\netclass\data\export\题干粘连答案段_截断清单_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','seq','pickable','截断后题干','旧题干'])
    for r in rows: w.writerow([r[0],r[1],r[2],r[3],clean(r[5]),clean(r[4])])
print('重建清单',len(rows),'行 ->',p)
