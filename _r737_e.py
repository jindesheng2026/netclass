import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
rows=db.qall("select seq, count(*) from questions where resource_id=731663 group by seq order by seq")
print(len(rows))
for r in rows: print(tuple(r))
print("---")
rows=db.qall("select seq, count(*) from questions where resource_id=737469 group by seq order by seq")
print(len(rows))
for r in rows: print(tuple(r))
